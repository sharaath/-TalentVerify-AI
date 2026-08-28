from uuid import UUID
from sqlalchemy.orm import Session
from app.repositories import SessionRepository, ResumeRepository, QuestionRepository, AnswerRepository
from app.services.rag_service import RAGService
from app.services.question_service import QuestionService
from app.db.models import Session as DBSession, Question, Answer

class SessionService:
    def __init__(
        self,
        db: Session,
        session_repo: SessionRepository,
        resume_repo: ResumeRepository,
        question_repo: QuestionRepository,
        answer_repo: AnswerRepository,
        rag_service: RAGService,
        question_service: QuestionService
    ):
        self.db = db
        self.session_repo = session_repo
        self.resume_repo = resume_repo
        self.question_repo = question_repo
        self.answer_repo = answer_repo
        self.rag_service = rag_service
        self.question_service = question_service

    def start_interview_session(self, resume_id: UUID, target_role: str) -> dict:
        """Starts a session and pre-generates the first question."""
        resume = self.resume_repo.get_by_id(resume_id)
        if not resume:
            raise ValueError("Resume not found")

        # Create session
        session = self.session_repo.create(resume_id, target_role)

        # Retrieve RAG context
        chunks = self.rag_service.get_context_for_interview(
            role=target_role,
            skills=resume.skills or [],
            technologies=resume.technologies or [],
            limit=5
        )

        # Generate first question
        first_q = self.question_service.generate_first_question(
            session=session,
            resume_skills=resume.skills or [],
            resume_tech=resume.technologies or [],
            retrieved_chunks=chunks
        )

        return {
            "session_id": session.id,
            "target_role": session.target_role,
            "status": session.status,
            "first_question": {
                "id": first_q.id,
                "question_text": first_q.question_text,
                "topic": first_q.topic,
                "difficulty": first_q.difficulty,
                "question_order": first_q.question_order,
                "source_chunks": first_q.source_chunks
            }
        }

    def submit_answer(self, session_id: UUID, question_id: UUID, answer_text: str) -> dict:
        """Saves current answer, evaluates it, and generates next question or completes session."""
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError("Session not found")
        if session.status == "COMPLETED":
            return {"status": "COMPLETED", "message": "Interview is already completed."}

        question = self.question_repo.get_by_id(question_id)
        if not question or question.session_id != session_id:
            raise ValueError("Question not found or does not belong to session")

        # Check if already answered
        existing_answer = self.answer_repo.get_by_question_id(question_id)
        if existing_answer:
            raise ValueError("Question has already been answered")

        # Evaluate and save answer
        answer = self.question_service.evaluate_answer(question, answer_text)

        # Fetch resume for keywords
        resume = self.resume_repo.get_by_id(session.resume_id)

        # Fetch history for adapting questions
        questions = self.question_repo.get_by_session_id(session_id)
        history = []
        for q in questions:
            ans = self.answer_repo.get_by_question_id(q.id)
            # Add current answer if database session is not flushed yet
            if q.id == question_id:
                history.append({
                    "order": q.question_order,
                    "question_text": q.question_text,
                    "answer_text": answer_text,
                    "feedback": answer.evaluation.get("feedback", "")
                })
            elif ans:
                history.append({
                    "order": q.question_order,
                    "question_text": q.question_text,
                    "answer_text": ans.answer_text,
                    "feedback": ans.evaluation.get("feedback", "")
                })

        # Retrieve next context chunks
        chunks = self.rag_service.get_context_for_interview(
            role=session.target_role,
            skills=resume.skills or [],
            technologies=resume.technologies or [],
            limit=5
        )

        # Generate next question
        next_q = self.question_service.generate_next_question(
            session=session,
            resume_skills=resume.skills or [],
            resume_tech=resume.technologies or [],
            retrieved_chunks=chunks,
            history=history
        )

        if not next_q:
            # Interview complete! Update session status
            self.session_repo.update_status(session_id, "COMPLETED")
            return {
                "status": "COMPLETED",
                "evaluation": answer.evaluation,
                "next_question": None
            }

        return {
            "status": "ACTIVE",
            "evaluation": answer.evaluation,
            "next_question": {
                "id": next_q.id,
                "question_text": next_q.question_text,
                "topic": next_q.topic,
                "difficulty": next_q.difficulty,
                "question_order": next_q.question_order,
                "source_chunks": next_q.source_chunks
            }
        }

    def get_session_summary(self, session_id: UUID) -> dict:
        """Compiles the final structured interview summary and scorecard."""
        session = self.session_repo.get_by_id(session_id)
        if not session:
            raise ValueError("Session not found")

        resume = self.resume_repo.get_by_id(session.resume_id)
        questions = self.question_repo.get_by_session_id(session_id)
        
        qa_pairs = []
        total_score = 0.0
        answered_count = 0
        topic_scores = {}

        for q in questions:
            ans = self.answer_repo.get_by_question_id(q.id)
            ans_data = None
            if ans:
                ans_data = {
                    "answer_text": ans.answer_text,
                    "evaluation": ans.evaluation,
                    "created_at": ans.created_at
                }
                score = ans.evaluation.get("score", 0.0)
                total_score += score
                answered_count += 1
                
                # Group scores by topic
                topic = q.topic or "General"
                if topic not in topic_scores:
                    topic_scores[topic] = []
                topic_scores[topic].append(score)

            qa_pairs.append({
                "question": {
                    "id": q.id,
                    "question_text": q.question_text,
                    "topic": q.topic,
                    "difficulty": q.difficulty,
                    "question_order": q.question_order,
                    "source_chunks": q.source_chunks
                },
                "answer": ans_data
            })

        avg_score = round(total_score / answered_count, 1) if answered_count > 0 else 0.0
        
        # Compile topic coverage ratings
        topic_coverage = []
        for topic, scores in topic_scores.items():
            avg_topic_score = sum(scores) / len(scores)
            if avg_topic_score >= 8.0:
                rating = "Strong"
            elif avg_topic_score >= 5.0:
                rating = "Needs Practice"
            else:
                rating = "Weak"
            topic_coverage.append({
                "topic": topic,
                "average_score": round(avg_topic_score, 1),
                "rating": rating
            })

        # Overall summary statement
        if avg_score >= 8.0:
            overall_insight = "Excellent performance! The candidate demonstrated strong command over core methodologies and technical implementation principles. Ready for deep dive panel rounds."
        elif avg_score >= 5.0:
            overall_insight = "Solid baseline performance. The candidate possesses correct high-level intuition but needs to brush up on specific configuration patterns, optimizations, and tradeoffs."
        else:
            overall_insight = "The candidate fell short of the role requirements. There are significant gaps in technical conceptual understanding and standard domain methodologies."

        return {
            "session_id": session.id,
            "target_role": session.target_role,
            "status": session.status,
            "candidate_skills": resume.skills or [],
            "candidate_technologies": resume.technologies or [],
            "overall_score": avg_score,
            "overall_insight": overall_insight,
            "topic_coverage": topic_coverage,
            "qa_pairs": qa_pairs
        }
