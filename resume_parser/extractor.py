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
        values: Dict[str, object] = {}
        for field_name, extractor in self._extractors.items():
            values[field_name] = extractor.extract(text)
        # Use dataclass field names to filter out unknown keys.
        valid_keys = set(asdict(ResumeData(name="", email="")).keys())
        filtered = {k: v for k, v in values.items() if k in valid_keys}
        return ResumeData(**filtered)  # type: ignore[arg-type]



