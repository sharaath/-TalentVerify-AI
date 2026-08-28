import re
import os
import pdfplumber
import anthropic
import json
from app.config import settings
from app.repositories.resume_repository import ResumeRepository

# Predefined technology and domain keyword mapping for rule-based parsing fallback
TECH_KEYWORDS = [
    # Languages
    "python", "javascript", "typescript", "java", "c\\+\\+", "c#", "go", "golang", "rust", "ruby", "php", "sql", "html", "css",
    # Frameworks / Libraries
    "fastapi", "django", "flask", "express", "spring boot", "react", "next\\.js", "vue", "angular", "node\\.js", "nextjs",
    "pytorch", "tensorflow", "scikit-learn", "sklearn", "keras", "pandas", "numpy", "opencv", "nltk", "spacy",
    # Database / Vector stores
    "postgresql", "postgres", "mysql", "mongodb", "redis", "sqlite", "chromadb", "chroma", "pinecone", "milvus", "weaviate", "elasticsearch",
    # DevOps / Cloud
    "docker", "kubernetes", "k8s", "aws", "azure", "gcp", "google cloud", "jenkins", "git", "github", "gitlab", "terraform"
]

SKILL_KEYWORDS = [
    "machine learning", "deep learning", "natural language processing", "nlp", "computer vision", "cv", "generative ai", "llm", "rag",
    "rest api", "graphql", "microservices", "system design", "data structures", "algorithms",
    "ci/cd", "agile", "scrum", "object oriented programming", "oop", "test driven development", "tdd"
]

DOMAIN_KEYWORDS = [
    "healthcare", "finance", "fintech", "e-commerce", "ecommerce", "saas", "cybersecurity", "analytics", "cloud computing",
    "web development", "mobile development", "artificial intelligence", "data science"
]

class ResumeService:
    def __init__(self, resume_repo: ResumeRepository):
        self.resume_repo = resume_repo

    def parse_resume(self, file_path: str, filename: str) -> dict:
        """Parses PDF resume, extracts skills, tech, domains, and stores it in the database."""
        raw_text = self._extract_text_from_pdf(file_path)
        
        # Extract skills, tech, and domains (using LLM or rule-based parser)
        if settings.ANTHROPIC_API_KEY:
            try:
                extracted = self._extract_with_llm(raw_text)
            except Exception as e:
                # Fallback to rule-based parser on LLM failure
                extracted = self._extract_rule_based(raw_text)
        else:
            extracted = self._extract_rule_based(raw_text)
            
        # Save to database
        resume_record = self.resume_repo.create(
            filename=filename,
            skills=extracted.get("skills", []),
            technologies=extracted.get("technologies", []),
            domains=extracted.get("domains", []),
            raw_text=raw_text
        )
        
        return {
            "id": resume_record.id,
            "filename": resume_record.filename,
            "skills": resume_record.skills,
            "technologies": resume_record.technologies,
            "domains": resume_record.domains,
            "created_at": resume_record.created_at
        }

    def _extract_text_from_pdf(self, file_path: str) -> str:
        """Extracts plain text from a PDF file using pdfplumber."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Resume file not found at {file_path}")
            
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
                    
        return "\n".join(text_parts)

    def _extract_rule_based(self, text: str) -> dict:
        """Rule-based regex-matching fallback for resume extraction."""
        text_lower = text.lower()
        
        extracted_tech = []
        for kw in TECH_KEYWORDS:
            # Use word boundaries around keyword search (except for c++)
            pattern = rf"\b{kw}\b" if kw != "c\\+\\+" else r"c\+\+"
            if re.search(pattern, text_lower):
                # Clean name back from regex pattern
                clean_name = kw.replace("\\", "")
                if clean_name == "k8s":
                    clean_name = "kubernetes"
                elif clean_name == "sklearn":
                    clean_name = "scikit-learn"
                extracted_tech.append(clean_name.title() if len(clean_name) > 3 else clean_name.upper())
                
        extracted_skills = []
        for kw in SKILL_KEYWORDS:
            if re.search(rf"\b{kw}\b", text_lower):
                extracted_skills.append(kw.title() if len(kw) > 3 else kw.upper())

        extracted_domains = []
        for kw in DOMAIN_KEYWORDS:
            if re.search(rf"\b{kw}\b", text_lower):
                extracted_domains.append(kw.title())

        # Clean duplicates and return
        return {
            "skills": list(set(extracted_skills)),
            "technologies": list(set(extracted_tech)),
            "domains": list(set(extracted_domains))
        }

    def _extract_with_llm(self, text: str) -> dict:
        """Helper to extract structured skills from resume using Claude LLM."""
        client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        
        prompt = f"""
Analyze the following resume text and extract the candidate's core skills, technologies, and domain exposure.
Provide your response strictly in valid JSON format with three keys:
- "skills" (list of strings representing high-level methodologies or concepts like 'Machine Learning', 'System Design')
- "technologies" (list of strings representing programming languages, databases, libraries, tools like 'Python', 'PostgreSQL', 'Docker')
- "domains" (list of strings representing industries or business areas like 'Finance', 'SaaS', 'Healthcare')

Do not include any pre-text, post-text, markdown tags, or explanations. Respond with just the raw JSON.

Resume Text:
---
{text}
---
"""
        response = client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=1000,
            temperature=0.0,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text.strip()
        # Clean up any potential markdown code blocks returned by Claude
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
            
        return json.loads(content.strip())
