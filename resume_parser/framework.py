from __future__ import annotations

from pathlib import Path
from typing import Dict, Mapping

from .extractor import ResumeExtractor
from .file_parsers import FileParser, PDFParser, WordParser
from .models import ResumeData


class ResumeParserFramework:
    """
    High-level orchestration layer for parsing resumes.

    Combines a `FileParser` (chosen by file suffix) with a `ResumeExtractor`
    composed of field-specific strategies.
    """

    def __init__(
        self,
        extractors: Mapping[str, object],
        parsers_by_suffix: Mapping[str, FileParser] | None = None,
    ) -> None:
        self._resume_extractor = ResumeExtractor(
            {k: v for k, v in extractors.items()}  # type: ignore[arg-type]
        )
        if parsers_by_suffix is None:
            parsers_by_suffix = {
                ".pdf": PDFParser(),
                ".docx": WordParser(),
            }
        self._parsers_by_suffix: Dict[str, FileParser] = dict(parsers_by_suffix)

    def parse_resume(self, file_path: str | Path) -> ResumeData:
        """
        Parse a resume file and extract structured data.

        The file parser is selected automatically based on the file suffix.
        All configured field extractors are applied to extract the resume data.

        Args:
            file_path: Path to the resume file (PDF or Word).

        Returns:
            ResumeData instance with extracted name, email, and skills.

        Raises:
            ValueError: If the file type is unsupported.
            FileNotFoundError: If the file does not exist.
            RuntimeError: If required parsing libraries are not installed.
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Resume file not found: {path}")

        suffix = path.suffix.lower()
        parser = self._parsers_by_suffix.get(suffix)
        if parser is None:
            raise ValueError(
                f"Unsupported file type: {suffix!r}. "
                f"Supported types: {list(self._parsers_by_suffix.keys())}"
            )
        text = parser.parse(path)
        return self._resume_extractor.extract(text)



