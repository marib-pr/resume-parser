from __future__ import annotations

import abc
import re
from typing import Dict, Iterable, List, Protocol


class FieldExtractor(abc.ABC):
    """Abstract base class for extracting one field from resume text."""

    @abc.abstractmethod
    def extract(self, text: str) -> object:
        """Extract a single field value from raw resume text."""


class LanguageModelClient(Protocol):
    """Protocol for pluggable LLM / ML-backed extraction strategies."""

    def complete(self, prompt: str) -> str:  # pragma: no cover - interface only
        ...


class NameExtractor(FieldExtractor):
    """
    Simple heuristic-based name extractor.

    Uses a naive heuristic: assumes the first non-empty line that contains
    a space and no '@' symbol is likely the candidate's name. This works
    for most standard resume formats where the name appears at the top.
    """

    def extract(self, text: str) -> str:
        """
        Extract the candidate's name from resume text.

        Args:
            text: Raw resume text.

        Returns:
            Extracted name string, or empty string if not found.
        """
        if not text or not text.strip():
            return ""

        # Very naive: assume the first non-empty line that contains a space
        # and no '@' is the candidate name line.
        for line in text.splitlines():
            candidate = line.strip()
            if not candidate:
                continue
            if "@" in candidate:
                continue
            if " " in candidate and len(candidate.split()) <= 4:
                return candidate
        return ""


class EmailExtractor(FieldExtractor):
    """
    Regex-based email extractor.

    Uses a standard email regex pattern to find the first valid email address
    in the resume text. Returns the first match found.
    """

    EMAIL_REGEX = re.compile(
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", re.IGNORECASE
    )

    def extract(self, text: str) -> str:
        """
        Extract the first email address from resume text.

        Args:
            text: Raw resume text.

        Returns:
            Extracted email string, or empty string if not found.
        """
        if not text:
            return ""
        match = self.EMAIL_REGEX.search(text)
        return match.group(0) if match else ""


class RegexSkillsExtractor(FieldExtractor):
    """
    Rule-based skills extractor using a predefined skills vocabulary.

    Matches skills from a provided vocabulary against the resume text using
    case-insensitive substring matching. Returns a sorted, deduplicated list.
    """

    def __init__(self, known_skills: Iterable[str]) -> None:
        """
        Initialize the extractor with a skills vocabulary.

        Args:
            known_skills: Iterable of skill names to search for in resumes.
        """
        self._skills = {s.lower(): s for s in known_skills}

    def extract(self, text: str) -> List[str]:
        """
        Extract skills from resume text by matching against the vocabulary.

        Args:
            text: Raw resume text.

        Returns:
            Sorted list of matched skills (using original casing from vocabulary).
        """
        if not text:
            return []
        text_lower = text.lower()
        found: List[str] = []
        for key, original in self._skills.items():
            if key in text_lower:
                found.append(original)
        return sorted(set(found))


class LLMSkillsExtractor(FieldExtractor):
    """
    LLM-backed skills extractor.

    This class demonstrates an ML/LLM-based strategy without tying the
    implementation to a specific provider. A concrete `LanguageModelClient`
    implementation can wrap OpenAI, Gemini, etc., with the API key provided
    via environment variables or external configuration.
    """

    def __init__(self, client: LanguageModelClient, skill_list: Iterable[str]) -> None:
        self._client = client
        # Provide the model with a canonical vocabulary to match against.
        self._skills: Dict[str, str] = {s.lower(): s for s in skill_list}

    def extract(self, text: str) -> List[str]:
        """
        Extract skills using an LLM, with regex fallback for robustness.

        Prompts the LLM to extract skills from the resume text, constrained
        to the provided vocabulary. If LLM parsing fails, falls back to
        rule-based regex matching.

        Args:
            text: Raw resume text.

        Returns:
            Sorted list of matched skills from the vocabulary.
        """
        if not text:
            return []

        vocabulary = ", ".join(sorted(self._skills.values()))
        prompt = (
            "You are a resume parser.\n"
            "Given the resume text below, return a JSON array of skills, "
            "chosen only from this vocabulary:\n"
            f"{vocabulary}\n\n"
            "Resume text:\n"
            f"{text}\n\n"
            "Respond with a JSON array of skill strings, e.g. [\"Python\", \"ML\"]."
        )
        raw = self._client.complete(prompt)

        # Be robust to simple JSON parsing issues; fall back to regex matching if needed.
        try:
            import json

            parsed = json.loads(raw)
            if isinstance(parsed, list):
                normalized = []
                for item in parsed:
                    if isinstance(item, str):
                        key = item.strip().lower()
                        if key in self._skills:
                            normalized.append(self._skills[key])
                return sorted(set(normalized))
        except Exception:
            pass

        # Fallback: use the simple rule-based matching against the skill vocabulary.
        return RegexSkillsExtractor(self._skills.values()).extract(text)



