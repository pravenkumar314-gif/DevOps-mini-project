"""
ChromaDB Service

Handles vector database operations.
"""

import chromadb

from backend.utils.logger import logger


class ChromaService:
    """
    Generic ChromaDB service.

    One instance = One Collection

    Example:
        ChromaService("resume_collection")

        ChromaService("jd_collection")
    """

    def __init__(self, collection_name: str):

        self.collection_name = collection_name

        self.client = chromadb.PersistentClient(
            path="data/vector_db"
        )

        self.collection = self.client.get_or_create_collection(
            name=self.collection_name
        )

    # ---------------------------------------------------------
    # Add Embeddings
    # ---------------------------------------------------------

    def add_embeddings(
        self,
        embedded_chunks: list[dict]
    ):

        logger.info(
            "Adding %d chunks to '%s'",
            len(embedded_chunks),
            self.collection_name
        )

        ids = []
        documents = []
        embeddings = []
        metadatas = []

        for chunk in embedded_chunks:

            ids.append(
                f"{chunk['document_name']}_{chunk['chunk_id']}"
            )

            documents.append(
                chunk["text"]
            )

            embeddings.append(
                chunk["embedding"]
            )

            metadatas.append({

                "document_name": chunk["document_name"],

                "chunk_id": chunk["chunk_id"],

                "chunk_index": chunk["chunk_index"]

            })

        self.collection.add(

            ids=ids,

            documents=documents,

            embeddings=embeddings,

            metadatas=metadatas

        )

        logger.info(
            "Total vectors in database: %d",
            self.collection.count()
        )

    # ---------------------------------------------------------
    # Search
    # ---------------------------------------------------------

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5
    ):

        logger.info(
            "Searching Collection: %s",
            self.collection_name
        )

        return self.collection.query(

            query_embeddings=[query_embedding],

            n_results=top_k

        )

    # ---------------------------------------------------------
    # Delete Existing Document
    # ---------------------------------------------------------

    def delete_document(
        self,
        document_name: str
    ):

        result = self.collection.get(

            where={
                "document_name": document_name
            }

        )

        if result["ids"]:

            self.collection.delete(
                ids=result["ids"]
            )

            logger.info(
                "Deleted old vectors for '%s'",
                document_name
            )

    # ---------------------------------------------------------
    # Count
    # ---------------------------------------------------------

    def count(self):

        return self.collection.count()

    # ---------------------------------------------------------
    # Reset Collection
    # ---------------------------------------------------------

    def reset_collection(self):

        existing = self.collection.get()

        if existing["ids"]:

            self.collection.delete(
                ids=existing["ids"]
            )

            logger.info(
                "Collection '%s' cleared",
                self.collection_name
            )