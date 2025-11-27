## Resume Parsing Framework

This repository contains a pluggable resume parsing framework

The framework extracts three structured fields from resumes:

- name: `string`
- email: `string`
- skills: `List[string]`

Example output:

```json
{
  "name": "John Smith",
  "email": "John.Smith@gmail.com",
  "skills": ["Machine Learning", "Python", "LLM"]
}
```

### Project Layout

- `resume_parser/`
  - `__init__.py`**: Package entrypoint, exports `ResumeParserFramework` and `ResumeData`.
  - **`models.py`**: Defines the `ResumeData` data class.
  - **`file_parsers.py`**: File parsing abstractions:
    - `FileParser` (abstract)
    - `PDFParser` (PDF implementation)
    - `WordParser` (Word `.docx` implementation)
  - **`field_extractors.py`**: Field extractor abstractions and implementations:
    - `FieldExtractor` (abstract)
    - `NameExtractor` (heuristic)
    - `EmailExtractor` (regex-based)
    - `RegexSkillsExtractor` (rule-based, vocabulary-driven)
    - `LLMSkillsExtractor` (ML/LLM-based, via `LanguageModelClient` protocol)
  - **`extractor.py`**: `ResumeExtractor` coordinator, orchestrates field-specific extractors.
  - **`framework.py`**: `ResumeParserFramework`, combines file parsers and `ResumeExtractor`.
- **`tests/`**
  - **`test_field_extractors.py`**: Unit tests for field extractors, including LLM-backed one.
  - **`test_framework.py`**: Tests high-level orchestration.
- **`requirements.txt`**: Python dependencies.
- **`README.md`**: This documentation.

### Design Overview

- Parser Abstraction
  - `FileParser` is an abstract base class with `parse(file_path: str | Path) -> str`.
  - `PDFParser` and `WordParser` implement this interface using `pdfplumber` and `python-docx`, respectively.

- **Field Extractor Abstraction**
  - `FieldExtractor` is an abstract base class with `extract(text: str) -> object`.
  - Concrete implementations:
    - `NameExtractor`: heuristic-based (first reasonable line without `@`).
    - `EmailExtractor`: regex-based email detection.
    - `RegexSkillsExtractor`: rule-based matching against a configurable skills vocabulary.
    - `LLMSkillsExtractor`: ML/LLM-based skills extraction using a pluggable `LanguageModelClient` protocol.

- **ResumeData**
  - `ResumeData` is a small `@dataclass` in `models.py` encapsulating `name`, `email`, and `skills`.

- **Resume Extraction Coordinator**
  - `ResumeExtractor` takes a dictionary of field extractors keyed by `ResumeData` field name.
  - It calls each extractor with the raw text and builds a `ResumeData` instance.

- **Framework Orchestration**
  - `ResumeParserFramework` accepts:
    - a mapping `extractors: Mapping[str, FieldExtractor]`
    - an optional `parsers_by_suffix: Mapping[str, FileParser]`
  - It exposes a single method:
    - `parse_resume(file_path: str | Path) -> ResumeData`
  - The parser is selected by file suffix (e.g. `.pdf`, `.docx`).

### Installation

1. **Create and activate a virtual environment** (recommended):

```bash
python -m venv .venv
source .venv/bin/activate  # on Windows: .venv\Scripts\activate
```

2. **Install dependencies**:

```bash
pip install -r requirements.txt
```

### Usage Examples

Below are minimal examples showing how to parse Word and PDF resumes with field-specific extractors.

#### Example: Parsing a Word Resume (`.docx`)

```python
from resume_parser import ResumeParserFramework, ResumeData
from resume_parser.field_extractors import (
    NameExtractor,
    EmailExtractor,
    RegexSkillsExtractor,
)

extractors = {
    "name": NameExtractor(),
    "email": EmailExtractor(),
    "skills": RegexSkillsExtractor(
        ["Python", "Machine Learning", "LLM", "Data Analysis"]
    ),
}

framework = ResumeParserFramework(extractors=extractors)

result: ResumeData = framework.parse_resume("examples/jane_doe_resume.docx")
print(result)
```

#### Example: Parsing a PDF Resume (`.pdf`)

```python
from resume_parser import ResumeParserFramework, ResumeData
from resume_parser.field_extractors import (
    NameExtractor,
    EmailExtractor,
    RegexSkillsExtractor,
)

extractors = {
    "name": NameExtractor(),
    "email": EmailExtractor(),
    "skills": RegexSkillsExtractor(
        ["Python", "Machine Learning", "LLM", "Data Analysis"]
    ),
}

framework = ResumeParserFramework(extractors=extractors)

result: ResumeData = framework.parse_resume("examples/jane_doe_resume.pdf")
print(result)
```

#### Example: Using an ML/LLM-Based Skills Extractor

```python
import os
from resume_parser import ResumeParserFramework
from resume_parser.field_extractors import (
    EmailExtractor,
    LLMSkillsExtractor,
    LanguageModelClient,
    NameExtractor,
)


class OpenAILanguageModelClient:
    """Example client wrapper (pseudo-implementation; do not hardcode keys)."""

    def __init__(self, model: str | None = None) -> None:
        import openai  # type: ignore[import-not-found]

        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY must be set in the environment or .env file.")

        # Allow overriding the model via the OPENAI_MODEL environment variable.
        self._client = openai.OpenAI(api_key=api_key)
        self._model = model or os.environ.get("OPENAI_MODEL", "gpt-4.1-mini")

    def complete(self, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or "[]"


skill_vocabulary = ["Python", "Machine Learning", "LLM", "Data Analysis"]
lm_client: LanguageModelClient = OpenAILanguageModelClient()

extractors = {
    "name": NameExtractor(),
    "email": EmailExtractor(),
    "skills": LLMSkillsExtractor(lm_client, skill_vocabulary),
}

framework = ResumeParserFramework(extractors=extractors)
result = framework.parse_resume("examples/jane_doe_resume.pdf")
print(result.skills)
```

> **Note**: The `OpenAILanguageModelClient` above is an example only.  
> You should configure your own client and API keys via environment variables or a secure secrets manager. **Do not commit API keys**.

### Running Tests

Tests are written with `pytest`.

```bash
pytest
```

The tests focus on:

- **Field extractors**:
  - Heuristic name extraction.
  - Regex-based email extraction.
  - Rule-based and LLM-based skills extraction (with a dummy client).
- **Framework orchestration**:
  - Ensuring the correct parser is used based on file suffix.
  - Coordinating field extractors to build a `ResumeData` instance.

### Notes Relative to the Assignment

- **Language**: Implemented in **Python**, as requested.
- **OOD Focus**:
  - Clear abstractions: `FileParser`, `FieldExtractor`, `ResumeExtractor`, `ResumeParserFramework`.
  - Concrete implementations for **PDF** and **Word** parsers.
  - Separate field-specific extractors, including an **LLM-backed** strategy for skills.
- **Extensibility**:
  - New file formats can be added by implementing `FileParser` and registering it by suffix.
  - New extraction strategies (regex, NER, rule-based, ML/LLM) can be added by implementing `FieldExtractor`.

You can now hook this framework into a CLI, web service, or batch job as needed, or extend the extractors to improve parsing accuracy while preserving the existing OOD. 



