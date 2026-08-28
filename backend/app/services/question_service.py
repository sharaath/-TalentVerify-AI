import json
import random
import logging
import anthropic
from app.config import settings
from app.db.models import Session as DBSession, Question, Answer
from app.repositories.question_repository import QuestionRepository
from app.repositories.answer_repository import AnswerRepository

logger = logging.getLogger(__name__)

# Predefined high-quality question templates for Mock Fallback by role
MOCK_QUESTIONS = {
    "ai/ml engineer": [
        {
            "topic": "Transformer Architectures",
            "question_text": "Explain how the self-attention mechanism works in a Transformer model. In what scenarios does multi-head attention perform better than single-head attention?",
            "difficulty": "Intermediate",
            "source_chunks": [{"id": "mock-chunk-1", "doc": "transformers_deep_dive.pdf", "page": 12, "text": "Self-attention computes dynamic weights between elements of a sequence..."}]
        },
        {
            "topic": "Loss Functions & Optimization",
            "question_text": "When training a deep classification model with highly imbalanced class distributions, what loss functions or training strategies would you implement to prevent the model from overfitting to the majority class?",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-2", "doc": "imbalanced_learning.pdf", "page": 4, "text": "Focal Loss down-weights easy examples and focuses on hard negatives..."}]
        },
        {
            "topic": "Vector Databases & RAG",
            "question_text": "Describe the main differences between HNSW (Hierarchical Navigable Small World) indexing and IVFFlat (Inverted File Flat) indexing in vector databases. How do they affect query latency and recall accuracy?",
            "difficulty": "Intermediate",
            "source_chunks": [{"id": "mock-chunk-3", "doc": "vector_db_essentials.pdf", "page": 8, "text": "HNSW constructs a multi-layer graph for fast similarity search at the expense of memory..."}]
        },
        {
            "topic": "Model Deployment & Quantization",
            "question_text": "How do post-training quantization (PTQ) and quantization-aware training (QAT) differ? In what edge computing environments is PTQ sufficient compared to QAT?",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-4", "doc": "model_compression.pdf", "page": 15, "text": "QAT simulates low-precision quantization during the forward/backward passes..."}]
        }
    ],
    "backend engineer": [
        {
            "topic": "Concurrency & Locking",
            "question_text": "What is the difference between Optimistic Concurrency Control (OCC) and Pessimistic Locking in PostgreSQL? Under what traffic profile would you choose OCC over Pessimistic Locking?",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-101", "doc": "postgres_internals.pdf", "page": 44, "text": "Pessimistic locking blocks writer transactions using SELECT FOR UPDATE..."}]
        },
        {
            "topic": "System Design & Caching",
            "question_text": "How would you handle the cache stampede (thundering herd) problem when a highly requested cache key expires simultaneously for millions of users?",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-102", "doc": "caching_at_scale.pdf", "page": 19, "text": "Cache stampedes are mitigated via mutual exclusion locks or background pre-calculation..."}]
        },
        {
            "topic": "API Design & Idempotency",
            "question_text": "How would you design a robust idempotency mechanism for a Stripe-like payment processing API to ensure double-submits are not double-charged? What data store and key schemas would you use?",
            "difficulty": "Intermediate",
            "source_chunks": [{"id": "mock-chunk-103", "doc": "api_design_patterns.pdf", "page": 27, "text": "Idempotency keys are saved in distributed stores like Redis with short TTLs..."}]
        },
        {
            "topic": "Database Sharding & Scaling",
            "question_text": "Compare horizontal database partitioning (sharding) by hash vs sharding by range. What challenges arise regarding cross-shard queries and how would you optimize them?",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-104", "doc": "distributed_databases.pdf", "page": 50, "text": "Hash sharding distributes writes evenly but turns range queries into scatter-gather events..."}]
        }
    ],
    "data scientist": [
        {
            "topic": "A/B Testing & Statistics",
            "question_text": "Explain the concept of statistical power in A/B testing. What factors directly impact statistical power, and how would you calculate the minimum sample size required for an experiment?",
            "difficulty": "Intermediate",
            "source_chunks": [{"id": "mock-chunk-201", "doc": "statistical_experiments.pdf", "page": 31, "text": "Statistical power (1 - Beta) represents the probability of correctly rejecting the null hypothesis..."}]
        },
        {
            "topic": "Feature Engineering & Dimension Reduction",
            "question_text": "When applying PCA (Principal Component Analysis) for dimensionality reduction, why is it critical to normalize/standardize features beforehand? What happens if you skip this step?",
            "difficulty": "Intermediate",
            "source_chunks": [{"id": "mock-chunk-202", "doc": "feature_engineering.pdf", "page": 10, "text": "PCA is sensitive to variances of the original variables. Unscaled features dominate eigenvectors..."}]
        },
        {
            "topic": "Supervised Learning & Tree Models",
            "question_text": "How does Gradient Boosting differ from Random Forest in terms of bias-variance trade-offs? Explain how XGBoost implements regularization to avoid overfitting.",
            "difficulty": "Advanced",
            "source_chunks": [{"id": "mock-chunk-203", "doc": "ensemble_methods.pdf", "page": 18, "text": "Gradient boosting reduces bias sequentially, whereas random forests average trees to reduce variance..."}]
        }
    ]
}

class QuestionService:
    def __init__(self, question_repo: QuestionRepository, answer_repo: AnswerRepository):
        self.question_repo = question_repo
        self.answer_repo = answer_repo
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY) if settings.ANTHROPIC_API_KEY else None

    def generate_first_question(self, session: DBSession, resume_skills: list, resume_tech: list, retrieved_chunks: list[dict]) -> Question:
        """Generates the initial interview question using RAG context or mock fallback."""
        return self._generate_and_save_question(
            session=session,
            history=[],
            resume_skills=resume_skills,
            resume_tech=resume_tech,
            retrieved_chunks=retrieved_chunks,
            order=1
        )

    def generate_next_question(self, session: DBSession, resume_skills: list, resume_tech: list, retrieved_chunks: list[dict], history: list[dict]) -> Question | None:
        """Generates the next question, optionally adapting difficulty or content based on previous answers."""
        order = self.question_repo.get_next_order(session.id)
        # Limit total questions in the interview session to 5 questions
        if order > 5:
            return None
            
        return self._generate_and_save_question(
            session=session,
            history=history,
            resume_skills=resume_skills,
            resume_tech=resume_tech,
            retrieved_chunks=retrieved_chunks,
            order=order
        )

    def evaluate_answer(self, question: Question, answer_text: str) -> Answer:
        """Evaluates a candidate's answer using Claude API or fallback matching heuristic."""
        if self.client:
            try:
                evaluation = self._evaluate_with_llm(question.question_text, answer_text, question.source_chunks)
            except Exception as e:
                logger.error(f"LLM Evaluation failed: {e}. Falling back to mock evaluation.")
                evaluation = self._evaluate_mock(question.question_text, answer_text)
        else:
            evaluation = self._evaluate_mock(question.question_text, answer_text)
            
        return self.answer_repo.create(
            question_id=question.id,
            answer_text=answer_text,
            evaluation=evaluation
        )

    def _generate_and_save_question(self, session: DBSession, history: list[dict], resume_skills: list, resume_tech: list, retrieved_chunks: list[dict], order: int) -> Question:
        """Runs generation logic (Claude/Mock) and saves it to DB."""
        # Clean target role for mock keys
        role_key = session.target_role.lower().strip()
        if "ai" in role_key or "ml" in role_key or "machine" in role_key:
            role_key = "ai/ml engineer"
        elif "data" in role_key:
            role_key = "data scientist"
        else:
            role_key = "backend engineer"

        if self.client:
            try:
                question_data = self._generate_with_llm(session.target_role, resume_skills, resume_tech, retrieved_chunks, history, order)
            except Exception as e:
                logger.error(f"LLM Question Generation failed: {e}. Falling back to mock question.")
                question_data = self._get_mock_question(role_key, history)
        else:
            question_data = self._get_mock_question(role_key, history)

        return self.question_repo.create(
            session_id=session.id,
            question_text=question_data["question_text"],
            topic=question_data["topic"],
            difficulty=question_data["difficulty"],
            source_chunks=question_data["source_chunks"],
            question_order=order
        )

    def _get_mock_question(self, role_key: str, history: list[dict]) -> dict:
        """Retrieves an unused static question template for the target role."""
        available = MOCK_QUESTIONS.get(role_key, MOCK_QUESTIONS["backend_engineer" if "backend" in role_key else "ai/ml engineer"])
        
        # Gather text of already asked questions from history
        asked_texts = [h["question_text"] for h in history]
        
        for q in available:
            if q["question_text"] not in asked_texts:
                return q
                
        # Default or fallback if all used
        fallback = available[0]
        # Return a modified version to avoid duplicate keys in testing
        return {
            "topic": fallback["topic"],
            "question_text": f"{fallback['question_text']} (Follow-up concept)",
            "difficulty": fallback["difficulty"],
            "source_chunks": fallback["source_chunks"]
        }

    def _generate_with_llm(self, role: str, skills: list, tech: list, chunks: list[dict], history: list[dict], order: int) -> dict:
        """Calls Anthropic API to generate a grounded, custom question."""
        context_str = "\n\n".join([f"Source Chunk [{c['id']}]:\n{c['text']}" for c in chunks])
        
        history_str = ""
        if history:
            history_str = "Conversation History:\n" + "\n".join([
                f"Question {h['order']}: {h['question_text']}\nAnswer: {h['answer_text']}\nEvaluation Feedback: {h['feedback']}"
                for h in history
            ])
            
        prompt = f"""
You are an expert technical interviewer. Generate the next interview question for a candidate applying for the role of "{role}".
The interview is currently on question {order} of 5.

Candidate Profile:
- Skills: {skills}
- Technologies: {tech}

{history_str}

Use the following grounding textbooks/articles contexts:
---
{context_str}
---

Requirements:
1. Ground the question strictly in the provided contexts. Do NOT ask generic questions (e.g. "What is your greatest strength?").
2. Focus on specific technical concepts from the contexts, and relate it where possible to the candidate's skills.
3. Keep the tone professional, technical, and scenario-based if applicable.
4. Adapt the difficulty: if the candidate answered the previous question well, increase the depth. If they struggled, ask a clarifying/foundational question on the topic.
5. Provide your output strictly in JSON format with three keys:
   - "topic" (short title of the concept)
   - "difficulty" ("Entry", "Intermediate", "Advanced")
   - "question_text" (the full question)
   - "source_chunks" (list of chunk IDs from the context used to formulate this question, e.g. ["chunk-1", "chunk-2"])

Respond with ONLY the JSON object. Do not include markdown wraps (like ```json) or explanations.
"""
        response = self.client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=1000,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
            
        data = json.loads(content.strip())
        
        # Map source chunk details from context list based on IDs returned
        source_metadata = []
        for cid in data.get("source_chunks", []):
            match = next((c for c in chunks if c["id"] == cid), None)
            if match:
                source_metadata.append({
                    "id": match["id"],
                    "doc": match["metadata"].get("source", "Unknown"),
                    "page": match["metadata"].get("page", 0),
                    "text": match["text"][:150] + "..."
                })
        if not source_metadata and chunks:
            # Fallback to the top chunk if LLM fails to list them correctly
            source_metadata = [{
                "id": chunks[0]["id"],
                "doc": chunks[0]["metadata"].get("source", "Unknown"),
                "page": chunks[0]["metadata"].get("page", 0),
                "text": chunks[0]["text"][:150] + "..."
            }]
            
        return {
            "topic": data.get("topic", "Technical Theory"),
            "difficulty": data.get("difficulty", "Intermediate"),
            "question_text": data.get("question_text", "Could you explain your project stack?"),
            "source_chunks": source_metadata
        }

    def _evaluate_with_llm(self, question: str, answer: str, source_chunks: list) -> dict:
        """Evaluates candidate answers using Anthropic Claude API."""
        context_str = "\n\n".join([f"Grounding Chunks:\n{c.get('text', '')}" for c in source_chunks])
        
        prompt = f"""
Evaluate the candidate's answer to the following technical question.
Question: {question}
Candidate's Answer: {answer}

Grounding Context:
{context_str}

Evaluate the correctness, depth, and clarity of the answer. Provide constructive feedback.
Format your output strictly as a JSON object with these keys:
- "score": A float between 0.0 and 10.0
- "correctness": One of "Correct", "Partially Correct", "Incorrect", "Vague"
- "feedback": 2-3 sentences explaining what was good or missing in their explanation.
- "suggestions": A list of 2-3 specific topics or terms they should review to improve.

Do not include any pre-text, post-text, markdown tags, or explanations. Respond with just the raw JSON.
"""
        response = self.client.messages.create(
            model=settings.CLAUDE_MODEL,
            max_tokens=800,
            temperature=0.2,
            messages=[{"role": "user", "content": prompt}]
        )
        
        content = response.content[0].text.strip()
        if content.startswith("```json"):
            content = content[7:-3]
        elif content.startswith("```"):
            content = content[3:-3]
            
        return json.loads(content.strip())

    def _evaluate_mock(self, question: str, answer: str) -> dict:
        """Static rule-based mock evaluation for offline testing."""
        answer_len = len(answer.strip())
        
        if answer_len < 10:
            return {
                "score": 1.0,
                "correctness": "Vague",
                "feedback": "The answer is too brief to evaluate. Please provide a more descriptive explanation to show your technical understanding.",
                "suggestions": ["Elaborate on core terms", "Provide concrete architectural examples"]
            }
            
        # Check for keyword overlap to give a slightly dynamic feel
        question_words = set(question.lower().split())
        answer_words = set(answer.lower().split())
        overlap = len(question_words.intersection(answer_words))
        
        score = min(4.0 + (overlap * 0.8) + (min(answer_len, 500) / 100), 10.0)
        score = round(score, 1)
        
        if score >= 8.0:
            correctness = "Correct"
            feedback = "Excellent response. You clearly explained the main concepts and structured your points logically with standard technical terminology."
            suggestions = ["Explain how you would scale this solution", "Discuss the edge-cases under failure scenarios"]
        elif score >= 5.0:
            correctness = "Partially Correct"
            feedback = "Good attempt. You identified key parts of the system, but missed some detail on implementation tradeoffs or performance considerations."
            suggestions = ["Review standard configuration details", "Examine latency and complexity profiles"]
        else:
            correctness = "Incorrect"
            feedback = "The response misses the core question concept. You mentioned related technologies but did not address the specific mechanism asked."
            suggestions = ["Read the fundamental architectural documentation", "Walk through execution tracing of this process"]
            
        return {
            "score": score,
            "correctness": correctness,
            "feedback": feedback,
            "suggestions": suggestions
        }
