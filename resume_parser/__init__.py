"""
Resume parsing framework package.

This package exposes the high-level `ResumeParserFramework` along with
core abstractions for file parsing and field extraction.
"""

from .framework import ResumeParserFramework
from .models import ResumeData

__all__ = ["ResumeParserFramework", "ResumeData"]



