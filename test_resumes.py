#!/usr/bin/env python3
"""Test script to parse the resumes in test_resumes/ folder."""

import os
from pathlib import Path

# Load environment variables from .env file if it exists
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # python-dotenv not installed, skip .env loading
    pass
from resume_parser import ResumeParserFramework, ResumeData
from resume_parser.field_extractors import (
    NameExtractor,
    EmailExtractor,
    RegexSkillsExtractor,
    LLMSkillsExtractor,
    LanguageModelClient,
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


class TestLanguageModelClient:
    """
    Test LLM client that uses OpenAI if available, otherwise falls back to regex.
    
    If OPENAI_API_KEY is set, uses real OpenAI API. Otherwise, returns empty JSON
    to trigger regex fallback in LLMSkillsExtractor.
    """
    
    def __init__(self) -> None:
        self._use_real_api = bool(os.environ.get("OPENAI_API_KEY"))
        if self._use_real_api:
            try:
                import openai
                self._client = openai.OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
                self._model = os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
            except ImportError:
                self._use_real_api = False
    
    def complete(self, prompt: str) -> str:
        if self._use_real_api:
            try:
                response = self._client.chat.completions.create(
                    model=self._model,
                    messages=[{"role": "user", "content": prompt}],
                )
                return response.choices[0].message.content or "[]"
            except Exception as e:
                print(f"   ⚠️  LLM API error: {e}, falling back to regex")
                return "invalid-json"  # Trigger fallback
        else:
            # No API key, return invalid JSON to trigger regex fallback
            return "invalid-json"


def test_resume(file_path: Path) -> None:
    """Test parsing a single resume file with both regex and LLM skills extractors."""
    print(f"\n{'='*60}")
    print(f"Testing: {file_path.name}")
    print(f"{'='*60}")
    
    # Test with RegexSkillsExtractor
    print(f"\n🔍 Method 1: Regex-based Skills Extraction")
    print(f"{'-'*60}")
    
    regex_extractors = {
        "name": NameExtractor(),
        "email": EmailExtractor(),
        "skills": RegexSkillsExtractor(skill_vocabulary),
    }
    
    framework_regex = ResumeParserFramework(extractors=regex_extractors)
    
    try:
        result_regex: ResumeData = framework_regex.parse_resume(file_path)
        
        print(f"✅ Parsing successful!")
        print(f"\n📋 Extracted Data (Regex):")
        print(f"   Name:   {result_regex.name if result_regex.name else '(not found)'}")
        print(f"   Email:  {result_regex.email if result_regex.email else '(not found)'}")
        print(f"   Skills: {result_regex.skills if result_regex.skills else '(none found)'}")
        print(f"           ({len(result_regex.skills)} skills found)")
        
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        result_regex = None
    
    # Test with LLMSkillsExtractor
    print(f"\n🤖 Method 2: LLM-based Skills Extraction")
    print(f"{'-'*60}")
    
    lm_client = TestLanguageModelClient()
    llm_extractors = {
        "name": NameExtractor(),
        "email": EmailExtractor(),
        "skills": LLMSkillsExtractor(lm_client, skill_vocabulary),
    }
    
    framework_llm = ResumeParserFramework(extractors=llm_extractors)
    
    try:
        result_llm: ResumeData = framework_llm.parse_resume(file_path)
        
        api_status = "✅ Using OpenAI API" if lm_client._use_real_api else "⚠️  No API key, using regex fallback"
        print(f"{api_status}")
        print(f"✅ Parsing successful!")
        print(f"\n📋 Extracted Data (LLM):")
        print(f"   Name:   {result_llm.name if result_llm.name else '(not found)'}")
        print(f"   Email:  {result_llm.email if result_llm.email else '(not found)'}")
        print(f"   Skills: {result_llm.skills if result_llm.skills else '(none found)'}")
        print(f"           ({len(result_llm.skills)} skills found)")
        
    except Exception as e:
        print(f"❌ Error: {type(e).__name__}: {e}")
        result_llm = None
    
    # Comparison
    if result_regex and result_llm:
        print(f"\n📊 Comparison:")
        print(f"{'-'*60}")
        print(f"   Name match:  {'✅' if result_regex.name == result_llm.name else '❌'}")
        print(f"   Email match: {'✅' if result_regex.email == result_llm.email else '❌'}")
        
        regex_skills_set = set(result_regex.skills)
        llm_skills_set = set(result_llm.skills)
        common_skills = regex_skills_set & llm_skills_set
        only_regex = regex_skills_set - llm_skills_set
        only_llm = llm_skills_set - regex_skills_set
        
        print(f"\n   Skills Comparison:")
        print(f"      Common:     {sorted(common_skills) if common_skills else '(none)'}")
        if only_regex:
            print(f"      Only Regex: {sorted(only_regex)}")
        if only_llm:
            print(f"      Only LLM:   {sorted(only_llm)}")
        
        # Final JSON output (using regex as default)
        print(f"\n📄 Final JSON Output (Regex method):")
        print(f"{{")
        print(f'  "name": "{result_regex.name}",')
        print(f'  "email": "{result_regex.email}",')
        print(f'  "skills": {result_regex.skills}')
        print(f"}}")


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

