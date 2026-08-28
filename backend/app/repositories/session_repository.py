from sqlalchemy.orm import Session
from app.db.models import Session as DBSession
from uuid import UUID

class SessionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, resume_id: UUID, target_role: str) -> DBSession:
        session = DBSession(
            resume_id=resume_id,
            target_role=target_role,
            status="ACTIVE"
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def get_by_id(self, session_id: UUID) -> DBSession | None:
        return self.db.query(DBSession).filter(DBSession.id == session_id).first()

    def update_status(self, session_id: UUID, status: str) -> DBSession | None:
        session = self.get_by_id(session_id)
        if session:
            session.status = status
            self.db.commit()
            self.db.refresh(session)
        return session
