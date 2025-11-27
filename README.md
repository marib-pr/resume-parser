## Resume Parsing Framework

A pluggable resume parsing framework. Extracts structured data (name, email, skills) from PDF and Word resume files.

**Output Format:**
```json
{
  "name": "John Smith",
  "email": "John.Smith@gmail.com",
  "skills": ["Machine Learning", "Python", "LLM"]
}
```

### Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

**Optional (for LLM-based extraction):** Create a `.env` file:
```
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
```

### Usage

#### Basic Example (PDF or Word)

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
result: ResumeData = framework.parse_resume("resume.pdf")  # or .docx
print(result)
```

#### LLM-Based Skills Extraction

```python
import os
from resume_parser import ResumeParserFramework
from resume_parser.field_extractors import (
    NameExtractor,
    EmailExtractor,
    LLMSkillsExtractor,
    LanguageModelClient,
)

class OpenAILanguageModelClient:
    def __init__(self, model: str | None = None) -> None:
        import openai
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY must be set in .env file")
        self._client = openai.OpenAI(api_key=api_key)
        self._model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")

    def complete(self, prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
        )
        return response.choices[0].message.content or "[]"

lm_client: LanguageModelClient = OpenAILanguageModelClient()
extractors = {
    "name": NameExtractor(),
    "email": EmailExtractor(),
    "skills": LLMSkillsExtractor(lm_client, ["Python", "Machine Learning", "LLM"]),
}

framework = ResumeParserFramework(extractors=extractors)
result = framework.parse_resume("resume.pdf")
```

### Design Overview

- **Parser Abstraction**: `FileParser` interface with `PDFParser` and `WordParser` implementations
- **Field Extractor Abstraction**: `FieldExtractor` interface with:
  - `NameExtractor` (heuristic-based)
  - `EmailExtractor` (regex-based)
  - `RegexSkillsExtractor` (rule-based, vocabulary-driven)
  - `LLMSkillsExtractor` (ML/LLM-based with regex fallback)
- **ResumeData**: Dataclass encapsulating name, email, and skills
- **ResumeExtractor**: Coordinates field-specific extractors
- **ResumeParserFramework**: Main interface combining parsers and extractors

### Running Tests

#### Unit Tests

```bash
pytest
```

**Test Coverage:** 29 tests covering happy paths, edge cases, and error scenarios.

#### Testing with Sample Resumes

Test the framework with actual resume files in the `test_resumes/` folder:

```bash
python test_resumes.py
```

This script will:
- Parse all PDF and Word resumes in `test_resumes/`
- Extract name, email, and skills
- Display results in a readable format

**Example output:**
```
Testing: resume.pdf
✅ Parsing successful!
📋 Extracted Data:
   Name:   John Smith
   Email:  john.smith@example.com
   Skills: ['Python', 'Machine Learning', 'LLM']
```

### Project Structure

```
resume_parser/
├── __init__.py          # Package exports
├── models.py            # ResumeData dataclass
├── file_parsers.py      # FileParser abstractions (PDF, Word)
├── field_extractors.py  # FieldExtractor implementations
├── extractor.py         # ResumeExtractor coordinator
└── framework.py         # ResumeParserFramework

tests/
├── test_field_extractors.py
└── test_framework.py
```

### Assignment Requirements

Language: Python  
OOD: Clear abstractions (`FileParser`, `FieldExtractor`), concrete implementations  
File Formats: PDF and Word parsers  
Field Extractors: Name, Email, Skills (with LLM-based strategy)  
Testing: Comprehensive test coverage (29 tests)  
Extensibility: Easy to add new parsers/extractors via interfaces
