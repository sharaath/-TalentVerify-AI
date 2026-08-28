from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from uuid import UUID
from app.db.session import get_db
from app.models.schemas import AnswerSubmitRequest, AnswerSubmitResponse
from app.repositories import SessionRepository, ResumeRepository, QuestionRepository, AnswerRepository
from app.services import SessionService, RAGService, QuestionService

router = APIRouter(prefix="/interview", tags=["Interview"])

def get_session_service(db: Session = Depends(get_db)) -> SessionService:
    session_repo = SessionRepository(db)
    resume_repo = ResumeRepository(db)
    question_repo = QuestionRepository(db)
    answer_repo = AnswerRepository(db)
    rag_service = RAGService()
    question_service = QuestionService(question_repo, answer_repo)
    
    return SessionService(
        db=db,
        session_repo=session_repo,
        resume_repo=resume_repo,
        question_repo=question_repo,
        answer_repo=answer_repo,
        rag_service=rag_service,
        question_service=question_service
    )

@router.post("/{session_id}/answer", response_model=AnswerSubmitResponse)
def submit_answer(
    session_id: UUID,
    request: AnswerSubmitRequest,
    service: SessionService = Depends(get_session_service)
):
    try:
        result = service.submit_answer(
            session_id=session_id,
            question_id=request.question_id,
            answer_text=request.answer_text
        )
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"An unexpected error occurred: {str(e)}"
        )
