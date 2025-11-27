from __future__ import annotations

import pytest
from pathlib import Path

from resume_parser.field_extractors import EmailExtractor, NameExtractor, RegexSkillsExtractor
from resume_parser.framework import ResumeParserFramework
from resume_parser.models import ResumeData


def test_framework_uses_correct_parser_and_extractors(tmp_path: Path) -> None:
    # Simulate a "Word" resume by writing plain text into a .docx-named file.
    # In real usage this would be a proper .docx file parsed by WordParser;
    # here we bypass that detail and inject a dummy parser.
    resume_text = "Jane Doe\njane.doe@example.com\nSkills: Python, Machine Learning"
    fake_file = tmp_path / "resume.docx"
    fake_file.write_text(resume_text, encoding="utf-8")

    class DummyWordParser:
        def parse(self, file_path: str | Path) -> str:
            return Path(file_path).read_text(encoding="utf-8")

    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
            "email": EmailExtractor(),
            "skills": RegexSkillsExtractor(["Python", "Machine Learning"]),
        },
        parsers_by_suffix={
            ".docx": DummyWordParser(),  # type: ignore[arg-type]
        },
    )

    result = framework.parse_resume(fake_file)
    assert isinstance(result, ResumeData)
    assert result.name == "Jane Doe"
    assert result.email == "jane.doe@example.com"
    assert sorted(result.skills) == ["Machine Learning", "Python"]


def test_framework_raises_error_for_unsupported_file_type(tmp_path: Path) -> None:
    fake_file = tmp_path / "resume.txt"
    fake_file.write_text("Some text", encoding="utf-8")

    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
            "email": EmailExtractor(),
            "skills": RegexSkillsExtractor([]),
        }
    )

    with pytest.raises(ValueError, match="Unsupported file type"):
        framework.parse_resume(fake_file)


def test_framework_raises_error_for_nonexistent_file(tmp_path: Path) -> None:
    fake_file = tmp_path / "nonexistent.pdf"

    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
            "email": EmailExtractor(),
            "skills": RegexSkillsExtractor([]),
        }
    )

    with pytest.raises(FileNotFoundError):
        framework.parse_resume(fake_file)


def test_framework_handles_empty_text(tmp_path: Path) -> None:
    fake_file = tmp_path / "empty.docx"
    fake_file.write_text("", encoding="utf-8")

    class DummyParser:
        def parse(self, file_path: str | Path) -> str:
            return ""

    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
            "email": EmailExtractor(),
            "skills": RegexSkillsExtractor([]),
        },
        parsers_by_suffix={
            ".docx": DummyParser(),  # type: ignore[arg-type]
        },
    )

    result = framework.parse_resume(fake_file)
    assert result.name == ""
    assert result.email == ""
    assert result.skills == []


def test_framework_handles_missing_extractors(tmp_path: Path) -> None:
    fake_file = tmp_path / "resume.docx"
    fake_file.write_text("Jane Doe\njane@example.com", encoding="utf-8")

    class DummyParser:
        def parse(self, file_path: str | Path) -> str:
            return Path(file_path).read_text(encoding="utf-8")

    # Only provide name extractor, missing email and skills
    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
        },
        parsers_by_suffix={
            ".docx": DummyParser(),  # type: ignore[arg-type]
        },
    )

    result = framework.parse_resume(fake_file)
    assert result.name == "Jane Doe"
    # Missing fields should have defaults
    assert result.email == ""  # Default from ResumeData
    assert result.skills == []  # Default from ResumeData


def test_framework_handles_path_object_and_string(tmp_path: Path) -> None:
    fake_file = tmp_path / "resume.docx"
    fake_file.write_text("Jane Doe\njane@example.com", encoding="utf-8")

    class DummyParser:
        def parse(self, file_path: str | Path) -> str:
            return Path(file_path).read_text(encoding="utf-8")

    framework = ResumeParserFramework(
        extractors={
            "name": NameExtractor(),
            "email": EmailExtractor(),
            "skills": RegexSkillsExtractor([]),
        },
        parsers_by_suffix={
            ".docx": DummyParser(),  # type: ignore[arg-type]
        },
    )

    # Test with Path object
    result1 = framework.parse_resume(fake_file)
    assert result1.name == "Jane Doe"

    # Test with string path
    result2 = framework.parse_resume(str(fake_file))
    assert result2.name == "Jane Doe"



