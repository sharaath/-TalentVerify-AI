import chromadb
from chromadb.utils import embedding_functions
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class RAGRetriever:
    def __init__(self):
        # Local SentenceTransformer embedding function
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"
        )
        # Persistent Chroma client
        self.client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)

    def _get_collection_name(self, role: str) -> str:
        """Normalizes target role to a valid Chroma collection name."""
        # Lowercase and replace non-alphanumeric with dashes
        clean_name = "".join([c if c.isalnum() else "-" for c in role.lower()]).strip("-")
        # Ensure name length is between 3 and 63 chars and starts/ends with alphanumeric
        return f"role-{clean_name}"[:63]

    def retrieve(self, role: str, skills: list[str], technologies: list[str], limit: int = 5) -> list[dict]:
        """Constructs targeted queries and retrieves top-k deduplicated chunks from ChromaDB."""
        collection_name = self._get_collection_name(role)
        
        try:
            # Check if the collection exists, otherwise return empty list
            collections = [c.name for c in self.client.list_collections()]
            if collection_name not in collections:
                logger.warning(f"Chroma collection '{collection_name}' does not exist. Available: {collections}")
                return []
                
            collection = self.client.get_collection(
                name=collection_name, 
                embedding_function=self.embedding_function
            )
        except Exception as e:
            logger.error(f"Error connecting to Chroma collection '{collection_name}': {e}")
            return []

        # Construct 2-3 target query strings based on role, skills, and technologies
        queries = []
        # Query 1: Core role concept
        queries.append(f"Core concepts, practices, and fundamentals of {role}")
        
        # Query 2: Combined skills and technologies
        if skills or technologies:
            skills_str = " ".join(skills[:3])
            tech_str = " ".join(technologies[:3])
            queries.append(f"{role} implementations using {skills_str} {tech_str}")
            
        # Query 3: Specific focus area
        if skills:
            queries.append(f"Advanced methodologies for {skills[-1]}")
            
        all_results = []
        seen_ids = set()
        
        # Search Chroma for each query
        for query_text in queries:
            try:
                results = collection.query(
                    query_texts=[query_text],
                    n_results=limit,
                    include=["documents", "metadatas", "distances"]
                )
                
                if not results or not results["ids"] or not results["ids"][0]:
                    continue
                    
                ids = results["ids"][0]
                documents = results["documents"][0]
                metadatas = results["metadatas"][0]
                distances = results["distances"][0] if "distances" in results else [0.0] * len(ids)
                
                for idx, chunk_id in enumerate(ids):
                    if chunk_id not in seen_ids:
                        seen_ids.add(chunk_id)
                        all_results.append({
                            "id": chunk_id,
                            "text": documents[idx],
                            "metadata": metadatas[idx] or {},
                            "score": 1.0 - distances[idx]  # Cosine similarity representation
                        })
            except Exception as e:
                logger.error(f"Error querying Chroma for '{query_text}': {e}")
                continue

        # Sort results by relevance score descending
        all_results.sort(key=lambda x: x["score"], reverse=True)
        return all_results[:limit]
