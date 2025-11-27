from __future__ import annotations

from dataclasses import asdict
from typing import Dict

from .field_extractors import FieldExtractor
from .models import ResumeData


class ResumeExtractor:
    """
    Coordinates field-specific extractors to build a `ResumeData` instance.

    The extractor map is keyed by the field name on `ResumeData`
    (e.g. "name", "email", "skills").
    """

    def __init__(self, extractors: Dict[str, FieldExtractor]) -> None:
        self._extractors = dict(extractors)

    def extract(self, text: str) -> ResumeData:
        """
        Extract all fields from resume text using configured extractors.

        Args:
            text: Raw resume text extracted from the file.

        Returns:
            ResumeData instance with all extracted fields.
        """
        if not text:
            # Return empty ResumeData if no text provided
            return ResumeData(name="", email="", skills=[])

        values: Dict[str, object] = {}
        for field_name, extractor in self._extractors.items():
            values[field_name] = extractor.extract(text)
        # Use dataclass field names to filter out unknown keys.
        valid_keys = set(asdict(ResumeData(name="", email="")).keys())
        filtered = {k: v for k, v in values.items() if k in valid_keys}
        # Provide defaults for required fields if not extracted
        defaults = {"name": "", "email": "", "skills": []}
        defaults.update(filtered)
        return ResumeData(**defaults)  # type: ignore[arg-type]



