import json
from enum import Enum
from typing import List, Dict, Any
from pydantic import BaseModel, Field
from langchain_community.document_loaders import PyPDFLoader
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from config import settings

class CandidateParser(BaseModel):
    name: str = Field(description="Full name of the candidate")
    email: str = Field(description="Email address of the candidate")
    phone: str = Field(description="Phone number of the candidate")
    skills: List[str] = Field(description="List of skills the candidate possesses")
    experience_years: int = Field(description="Total years of professional experience")
    projects: List[str] = Field(description="List of significant projects worked on")

def extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from PDF."""
    try:
        loader = PyPDFLoader(file_path)
        documents = loader.load()
        text = "\n".join([doc.page_content for doc in documents])
        return text
    except Exception as e:
        print(f"Error loading PDF: {e}")
        return ""

def parse_resume(file_path: str) -> Dict[str, Any]:
    """Parse a resume PDF and extract structured data using LLM."""
    text = extract_text_from_pdf(file_path)
    
    if not text.strip():
        # Fallback empty structure
        return {
            "name": "Unknown",
            "email": "",
            "phone": "",
            "skills": [],
            "experience_years": 0,
            "projects": [],
            "raw_text": ""
        }

    # Use OpenAI to parse structure
    if not settings.OPENAI_API_KEY:
        # Provide a basic heuristic parser or mock data if no key to prevent crashing
        return {
            "name": "Mock Candidate",
            "email": "mock@example.com",
            "phone": "555-555-5555",
            "skills": ["Python", "FastAPI", "Mocking"],
            "experience_years": 2,
            "projects": ["Mock DB Integration"],
            "raw_text": text
        }
        
    try:
        llm = ChatOpenAI(
            model="gemini-1.5-flash",
            temperature=0,
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        ).with_structured_output(CandidateParser)
        
        prompt = PromptTemplate(
            template="Extract the following information from the resume text.\n\nResume Text:\n{text}\n",
            input_variables=["text"]
        )
        
        message = prompt.format(text=text[:4000]) # Avoid token limits for extremely long resumes
        parsed_data = llm.invoke(message)
        
        result = parsed_data.dict()
        result["raw_text"] = text
        return result
        
    except Exception as e:
        print(f"Error parsing with LLM: {e}")
        return {
            "name": "Unknown (Parser Error)",
            "email": "",
            "phone": "",
            "skills": [],
            "experience_years": 0,
            "projects": [],
            "raw_text": text
        }
