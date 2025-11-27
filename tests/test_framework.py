from __future__ import annotations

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



