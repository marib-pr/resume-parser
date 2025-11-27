#!/usr/bin/env python3
"""Test script to parse the resumes in test_resumes/ folder."""

from pathlib import Path
from resume_parser import ResumeParserFramework, ResumeData
from resume_parser.field_extractors import (
    NameExtractor,
    EmailExtractor,
    RegexSkillsExtractor,
)

# Common skills vocabulary for testing
skill_vocabulary = [
    "Python",
    "Machine Learning",
    "LLM",
    "Data Analysis",
    "Java",
    "JavaScript",
    "SQL",
    "React",
    "Node.js",
    "AWS",
    "Docker",
    "Kubernetes",
    "Git",
    "Agile",
    "Scrum",
    "TensorFlow",
    "PyTorch",
    "Pandas",
    "NumPy",
    "Scikit-learn",
]

def test_resume(file_path: Path) -> None:
    """Test parsing a single resume file."""
    print(f"\n{'='*60}")
    print(f"Testing: {file_path.name}")
    print(f"{'='*60}")
    
    extractors = {
        "name": NameExtractor(),
        "email": EmailExtractor(),
        "skills": RegexSkillsExtractor(skill_vocabulary),
    }
    
    framework = ResumeParserFramework(extractors=extractors)
    
    try:
        result: ResumeData = framework.parse_resume(file_path)
        
        print(f"\n✅ Parsing successful!")
        print(f"\n📋 Extracted Data:")
        print(f"   Name:   {result.name if result.name else '(not found)'}")
        print(f"   Email:  {result.email if result.email else '(not found)'}")
        print(f"   Skills: {result.skills if result.skills else '(none found)'}")
        print(f"           ({len(result.skills)} skills found)")
        
        # Print as JSON-like format
        print(f"\n📄 JSON Output:")
        print(f"{{")
        print(f'  "name": "{result.name}",')
        print(f'  "email": "{result.email}",')
        print(f'  "skills": {result.skills}')
        print(f"}}")
        
    except FileNotFoundError as e:
        print(f"❌ Error: File not found - {e}")
    except ValueError as e:
        print(f"❌ Error: {e}")
    except RuntimeError as e:
        print(f"❌ Error: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {type(e).__name__}: {e}")


def main():
    """Test all resumes in the test_resumes folder."""
    test_resumes_dir = Path("test_resumes")
    
    if not test_resumes_dir.exists():
        print(f"❌ Error: {test_resumes_dir} directory not found")
        return
    
    resume_files = list(test_resumes_dir.glob("*.pdf")) + list(test_resumes_dir.glob("*.docx"))
    
    if not resume_files:
        print(f"❌ No resume files found in {test_resumes_dir}")
        return
    
    print(f"Found {len(resume_files)} resume file(s) to test")
    
    for resume_file in sorted(resume_files):
        test_resume(resume_file)
    
    print(f"\n{'='*60}")
    print("Testing complete!")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    main()

