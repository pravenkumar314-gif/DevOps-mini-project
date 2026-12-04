"""
Embedding Service

Provides shared SentenceTransformer embeddings
for document processing and semantic search.
"""

from sentence_transformers import SentenceTransformer

from backend.utils.exceptions import EmbeddingError
from backend.utils.logger import logger


class EmbeddingService:

    # --------------------------------------------------
    # Shared Model
    # --------------------------------------------------

    _model = None

    MODEL_NAME = "all-MiniLM-L6-v2"

    # --------------------------------------------------
    # Initialization
    # --------------------------------------------------

    def __init__(self):

        if EmbeddingService._model is None:

            logger.info(
                "Loading embedding model: %s",
                self.MODEL_NAME
            )

            EmbeddingService._model = SentenceTransformer(
                self.MODEL_NAME
            )

            logger.info(
                "Embedding model loaded successfully"
            )

    # --------------------------------------------------
    # Model Access
    # --------------------------------------------------

    @property
    def model(self):

        return EmbeddingService._model

    # --------------------------------------------------
    # Document Embeddings
    # --------------------------------------------------

    def generate_embeddings(
        self,
        chunks: list[dict]
    ) -> list[dict]:

        embedded_chunks = []

        try:

            for chunk in chunks:

                vector = self.model.encode(
                    chunk["text"],
                    convert_to_numpy=True
                ).tolist()

                embedded_chunks.append(
                    {
                        **chunk,
                        "embedding": vector
                    }
                )

            return embedded_chunks

        except Exception as error:

            raise EmbeddingError(
                f"Embedding generation failed: {error}"
            ) from error

    # --------------------------------------------------
    # Query Embedding
    # --------------------------------------------------

    def generate_query_embedding(
        self,
        question: str
    ) -> list[float]:

        try:

            return self.model.encode(
                question,
                convert_to_numpy=True
            ).tolist()

        except Exception as error:

            raise EmbeddingError(
                f"Query embedding failed: {error}"
            ) from error