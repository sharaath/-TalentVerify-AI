from sqlalchemy.orm import Session
from app.db.models import Question
from uuid import UUID

class QuestionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, session_id: UUID, question_text: str, topic: str, difficulty: str, source_chunks: list, question_order: int) -> Question:
        question = Question(
            session_id=session_id,
            question_text=question_text,
            topic=topic,
            difficulty=difficulty,
            source_chunks=source_chunks,
            question_order=question_order
        )
        self.db.add(question)
        self.db.commit()
        self.db.refresh(question)
        return question

    def get_by_id(self, question_id: UUID) -> Question | None:
        return self.db.query(Question).filter(Question.id == question_id).first()

    def get_by_session_id(self, session_id: UUID) -> list[Question]:
        return self.db.query(Question).filter(Question.session_id == session_id).order_by(Question.question_order).all()

    def get_next_order(self, session_id: UUID) -> int:
        count = self.db.query(Question).filter(Question.session_id == session_id).count()
        return count + 1
