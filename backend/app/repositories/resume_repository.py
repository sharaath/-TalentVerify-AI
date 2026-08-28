from sqlalchemy.orm import Session
from app.db.models import Resume
from uuid import UUID

class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, filename: str, skills: list, technologies: list, domains: list, raw_text: str) -> Resume:
        resume = Resume(
            filename=filename,
            skills=skills,
            technologies=technologies,
            domains=domains,
            raw_text=raw_text
        )
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def get_by_id(self, resume_id: UUID) -> Resume | None:
        return self.db.query(Resume).filter(Resume.id == resume_id).first()
