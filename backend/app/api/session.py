from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.schemas import SessionStartRequest, SessionStartResponse
from app.repositories import SessionRepository, ResumeRepository, QuestionRepository, AnswerRepository
from app.services import SessionService, RAGService, QuestionService

router = APIRouter(prefix="/session", tags=["Session"])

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

@router.post("/start", response_model=SessionStartResponse)
def start_session(
    request: SessionStartRequest,
    service: SessionService = Depends(get_session_service)
):
    try:
        result = service.start_interview_session(request.resume_id, request.target_role)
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
