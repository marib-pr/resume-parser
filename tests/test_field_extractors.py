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



