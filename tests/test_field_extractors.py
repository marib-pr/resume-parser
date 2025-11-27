from __future__ import annotations

from resume_parser.field_extractors import (
    EmailExtractor,
    LLMSkillsExtractor,
    NameExtractor,
    RegexSkillsExtractor,
)


def test_name_extractor_picks_first_reasonable_line() -> None:
    text = "\n\nJane Doe\nSenior Engineer\njane@example.com"
    extractor = NameExtractor()
    assert extractor.extract(text) == "Jane Doe"


def test_email_extractor_finds_first_email() -> None:
    text = "Contact: jane.doe+test@example.co.uk for more info."
    extractor = EmailExtractor()
    assert extractor.extract(text) == "jane.doe+test@example.co.uk"


def test_regex_skills_extractor_matches_known_skills_case_insensitively() -> None:
    text = "Experienced in python, Machine learning, and data analysis."
    extractor = RegexSkillsExtractor(["Python", "Machine Learning", "C++"])
    skills = extractor.extract(text)
    assert set(skills) == {"Python", "Machine Learning"}


class DummyLMClient:
    def __init__(self, response: str) -> None:
        self._response = response

    def complete(self, prompt: str) -> str:  # pragma: no cover - trivial
        return self._response


def test_llm_skills_extractor_uses_model_output_when_valid_json() -> None:
    client = DummyLMClient('["Python", "Machine Learning"]')
    extractor = LLMSkillsExtractor(client, ["Python", "Machine Learning", "C++"])
    skills = extractor.extract("Resume text")
    assert set(skills) == {"Python", "Machine Learning"}


def test_llm_skills_extractor_falls_back_to_regex_on_bad_json() -> None:
    client = DummyLMClient("not-json")
    extractor = LLMSkillsExtractor(client, ["Python", "Machine Learning"])
    text = "I have experience with python."
    skills = extractor.extract(text)
    assert skills == ["Python"]


# Edge case tests for NameExtractor
def test_name_extractor_handles_empty_text() -> None:
    extractor = NameExtractor()
    assert extractor.extract("") == ""
    assert extractor.extract("   \n\n   ") == ""


def test_name_extractor_handles_no_name_found() -> None:
    # Text with no reasonable name line (all lines have @ or no space)
    text = "jane@example.com\n123456\n---"
    extractor = NameExtractor()
    assert extractor.extract(text) == ""


def test_name_extractor_handles_long_name() -> None:
    text = "Jane Marie Doe Smith\nEngineer"
    extractor = NameExtractor()
    # Should still extract if <= 4 words
    assert extractor.extract(text) == "Jane Marie Doe Smith"


def test_name_extractor_skips_email_lines() -> None:
    text = "jane.doe@example.com\nJane Doe\nEngineer"
    extractor = NameExtractor()
    assert extractor.extract(text) == "Jane Doe"


# Edge case tests for EmailExtractor
def test_email_extractor_handles_empty_text() -> None:
    extractor = EmailExtractor()
    assert extractor.extract("") == ""


def test_email_extractor_handles_no_email_found() -> None:
    text = "Jane Doe\nSenior Engineer\nPython Developer"
    extractor = EmailExtractor()
    assert extractor.extract(text) == ""


def test_email_extractor_handles_multiple_emails() -> None:
    text = "Contact: jane@example.com or backup@test.com"
    extractor = EmailExtractor()
    # Should return first match
    assert extractor.extract(text) == "jane@example.com"


def test_email_extractor_handles_complex_email_formats() -> None:
    text = "Email: jane.doe+work@subdomain.example.co.uk"
    extractor = EmailExtractor()
    assert extractor.extract(text) == "jane.doe+work@subdomain.example.co.uk"


# Edge case tests for RegexSkillsExtractor
def test_regex_skills_extractor_handles_empty_text() -> None:
    extractor = RegexSkillsExtractor(["Python", "Java"])
    assert extractor.extract("") == []


def test_regex_skills_extractor_handles_no_skills_found() -> None:
    text = "Jane Doe\nEngineer\nNo relevant skills mentioned"
    extractor = RegexSkillsExtractor(["Python", "Java"])
    assert extractor.extract(text) == []


def test_regex_skills_extractor_handles_empty_vocabulary() -> None:
    extractor = RegexSkillsExtractor([])
    text = "Python developer"
    assert extractor.extract(text) == []


def test_regex_skills_extractor_deduplicates_skills() -> None:
    text = "Python Python python PYTHON"
    extractor = RegexSkillsExtractor(["Python"])
    skills = extractor.extract(text)
    assert skills == ["Python"]


def test_regex_skills_extractor_handles_partial_word_matches() -> None:
    # Should match "Python" even if it's part of a word
    text = "Pythonista developer"
    extractor = RegexSkillsExtractor(["Python"])
    # Note: current implementation matches substrings, so this will match
    skills = extractor.extract(text)
    assert "Python" in skills


# Edge case tests for LLMSkillsExtractor
def test_llm_skills_extractor_handles_empty_text() -> None:
    client = DummyLMClient('[]')
    extractor = LLMSkillsExtractor(client, ["Python"])
    assert extractor.extract("") == []


def test_llm_skills_extractor_handles_empty_json_array() -> None:
    client = DummyLMClient("[]")
    extractor = LLMSkillsExtractor(client, ["Python", "Java"])
    skills = extractor.extract("Some resume text")
    assert skills == []


def test_llm_skills_extractor_handles_invalid_json_structure() -> None:
    client = DummyLMClient('{"skills": ["Python"]}')  # Not an array
    extractor = LLMSkillsExtractor(client, ["Python", "Java"])
    text = "Python developer"
    # Should fall back to regex
    skills = extractor.extract(text)
    assert "Python" in skills


def test_llm_skills_extractor_handles_skills_not_in_vocabulary() -> None:
    client = DummyLMClient('["Rust", "Python"]')  # Rust not in vocabulary
    extractor = LLMSkillsExtractor(client, ["Python", "Java"])
    skills = extractor.extract("Resume text")
    # Should only return Python, not Rust
    assert skills == ["Python"]


def test_llm_skills_extractor_handles_non_string_items() -> None:
    client = DummyLMClient('[123, "Python", null]')  # Mixed types
    extractor = LLMSkillsExtractor(client, ["Python"])
    skills = extractor.extract("Resume text")
    # Should only return valid string skills
    assert skills == ["Python"]



