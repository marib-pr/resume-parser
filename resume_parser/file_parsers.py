from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Protocol


class FileParser(ABC):
    """Abstract base class for parsing resume files into raw text."""

    @abstractmethod
    def parse(self, file_path: str | Path) -> str:
        """Parse the file and return its textual contents."""


class PDFParser(FileParser):
    """Concrete parser for PDF resumes."""

    def parse(self, file_path: str | Path) -> str:
        try:
            import pdfplumber  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "pdfplumber is required to parse PDF files. "
                "Install dependencies with `pip install -r requirements.txt`."
            ) from exc

        path = Path(file_path)
        text_parts: list[str] = []
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text() or ""
                text_parts.append(page_text)
        return "\n".join(text_parts)


class WordParser(FileParser):
    """Concrete parser for Word (`.docx`) resumes."""

    def parse(self, file_path: str | Path) -> str:
        try:
            import docx  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "python-docx is required to parse Word files. "
                "Install dependencies with `pip install -r requirements.txt`."
            ) from exc

        path = Path(file_path)
        document = docx.Document(path)
        paragraphs = [p.text for p in document.paragraphs if p.text]
        return "\n".join(paragraphs)


class TextNormalizer(Protocol):
    """Optional hook for injecting text normalization / pre-processing."""

    def __call__(self, text: str) -> str:  # pragma: no cover - protocol
        ...



