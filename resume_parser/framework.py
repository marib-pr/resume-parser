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
        path = Path(file_path)
        suffix = path.suffix.lower()
        parser = self._parsers_by_suffix.get(suffix)
        if parser is None:
            raise ValueError(f"Unsupported file type: {suffix!r}")
        text = parser.parse(path)
        return self._resume_extractor.extract(text)



