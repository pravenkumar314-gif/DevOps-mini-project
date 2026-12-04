"""
Semantic Search Service
"""

from backend.embeddings.embedding_service import EmbeddingService
from backend.vectorstore.chroma_service import ChromaService


class SearchService:

    def __init__(self,collection_name: str):

        self.embedding_service = EmbeddingService()

        self.chroma_service = ChromaService(
            collection_name
        )

    def search(self,question: str,top_k: int = 5):

        query_vector = (

            self.embedding_service.generate_query_embedding(question)

        )

        result = self.chroma_service.search(
            query_embedding=query_vector,
            top_k=top_k
        )

        return result