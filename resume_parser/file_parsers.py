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
        """
        Parse a PDF file and extract its textual contents.

        Args:
            file_path: Path to the PDF file.

        Returns:
            Extracted text from all pages, joined by newlines.

        Raises:
            RuntimeError: If pdfplumber is not installed.
            FileNotFoundError: If the file does not exist.
            ValueError: If the file cannot be parsed as a PDF.
        """
        try:
            import pdfplumber  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "pdfplumber is required to parse PDF files. "
                "Install dependencies with `pip install -r requirements.txt`."
            ) from exc

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF file not found: {path}")

        try:
            text_parts: list[str] = []
            with pdfplumber.open(path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text() or ""
                    text_parts.append(page_text)
            return "\n".join(text_parts) if text_parts else ""
        except Exception as exc:
            raise ValueError(f"Failed to parse PDF file: {path}") from exc


class WordParser(FileParser):
    """Concrete parser for Word (`.docx`) resumes."""

    def parse(self, file_path: str | Path) -> str:
        """
        Parse a Word (.docx) file and extract its textual contents.

        Args:
            file_path: Path to the .docx file.

        Returns:
            Extracted text from all paragraphs, joined by newlines.

        Raises:
            RuntimeError: If python-docx is not installed.
            FileNotFoundError: If the file does not exist.
            ValueError: If the file cannot be parsed as a Word document.
        """
        try:
            import docx  # type: ignore[import-not-found]
        except ImportError as exc:
            raise RuntimeError(
                "python-docx is required to parse Word files. "
                "Install dependencies with `pip install -r requirements.txt`."
            ) from exc

        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Word file not found: {path}")

        try:
            document = docx.Document(path)
            paragraphs = [p.text for p in document.paragraphs if p.text]
            return "\n".join(paragraphs) if paragraphs else ""
        except Exception as exc:
            raise ValueError(f"Failed to parse Word file: {path}") from exc


class TextNormalizer(Protocol):
    """Optional hook for injecting text normalization / pre-processing."""

    def __call__(self, text: str) -> str:  # pragma: no cover - protocol
        ...



