from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime

class SessionStartRequest(BaseModel):
    resume_id: UUID = Field(..., description="ID of the parsed resume")
    target_role: str = Field(..., min_length=2, max_length=100, description="Target role (e.g. Backend Engineer)")

class SourceChunk(BaseModel):
    id: str
    doc: str
    page: int
    text: str

class QuestionResponse(BaseModel):
    id: UUID
    question_text: str
    topic: str | None = None
    difficulty: str | None = None
    question_order: int
    source_chunks: list[SourceChunk] | None = None

    class Config:
        from_attributes = True

class SessionStartResponse(BaseModel):
    session_id: UUID
    target_role: str
    status: str
    first_question: QuestionResponse

class AnswerSubmitRequest(BaseModel):
    question_id: UUID
    answer_text: str = Field(..., min_length=5, description="Candidate's technical response")

class AnswerEvaluation(BaseModel):
    score: float
    correctness: str
    feedback: str
    suggestions: list[str]

class AnswerSubmitResponse(BaseModel):
    status: str  # ACTIVE or COMPLETED
    evaluation: AnswerEvaluation
    next_question: QuestionResponse | None = None

class TopicCoverage(BaseModel):
    topic: str
    average_score: float
    rating: str

class QuestionAnswerResponse(BaseModel):
    answer_text: str
    evaluation: AnswerEvaluation
    created_at: datetime

    class Config:
        from_attributes = True

class QAPair(BaseModel):
    question: QuestionResponse
    answer: QuestionAnswerResponse | None = None

class SessionSummaryResponse(BaseModel):
    session_id: UUID
    target_role: str
    status: str
    candidate_skills: list[str]
    candidate_technologies: list[str]
    overall_score: float
    overall_insight: str
    topic_coverage: list[TopicCoverage]
    qa_pairs: list[QAPair]

    class Config:
        from_attributes = True
