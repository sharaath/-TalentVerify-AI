from sqlalchemy.orm import Session
from app.db.models import Answer
from uuid import UUID

class AnswerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, question_id: UUID, answer_text: str, evaluation: dict) -> Answer:
        answer = Answer(
            question_id=question_id,
            answer_text=answer_text,
            evaluation=evaluation
        )
        self.db.add(answer)
        self.db.commit()
        self.db.refresh(answer)
        return answer

    def get_by_question_id(self, question_id: UUID) -> Answer | None:
        return self.db.query(Answer).filter(Answer.question_id == question_id).first()
