from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class ResumeData:
    """Structured representation of the key resume fields."""

    name: str
    email: str
    skills: List[str] = field(default_factory=list)



