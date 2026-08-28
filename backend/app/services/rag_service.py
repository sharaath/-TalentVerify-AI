from app.rag.retriever import RAGRetriever

class RAGService:
    def __init__(self, retriever: RAGRetriever = None):
        self.retriever = retriever or RAGRetriever()

    def get_context_for_interview(self, role: str, skills: list[str], technologies: list[str], limit: int = 5) -> list[dict]:
        """Retrieves and formats relevant knowledge base chunks for interview question generation."""
        chunks = self.retriever.retrieve(
            role=role,
            skills=skills,
            technologies=technologies,
            limit=limit
        )
        return chunks
