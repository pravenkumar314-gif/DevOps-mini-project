"""
RAG Service

Performs:
1. Semantic Search
2. Context Building
3. Prompt Generation
4. LLM Answer Generation
"""

from backend.services.search_service import SearchService
from backend.prompts.recruiter_prompt import RecruiterPrompt
from backend.llm.llm_service import LLMService


class RAGService:

    def __init__(
        self,
        collection_name: str
    ):
        """
        Generic RAG Service.

        Example:

            RAGService(settings.RESUME_COLLECTION)

            RAGService(settings.JD_COLLECTION)
        """

        self.search_service = SearchService(
            collection_name
        )

        self.llm_service = LLMService()

    # ----------------------------------------------------
    # Build Context
    # ----------------------------------------------------

    def _build_context(
        self,
        search_result
    ) -> str:

        documents = search_result.get(
            "documents",
            []
        )

        metadatas = search_result.get(
            "metadatas",
            []
        )

        if not documents:
            return ""

        context_parts = []

        for document, metadata in zip(
            documents[0],
            metadatas[0]
        ):

            context_parts.append(

                f"""
[Source: {metadata['document_name']} | Chunk {metadata['chunk_id']}]

{document}
"""

            )

        return "\n\n".join(
            context_parts
        )
    # ----------------------------------------------------
    # Retrieve Context Only
    # ----------------------------------------------------

    def retrieve_context(
        self,
        question: str
    ):
        """
        Retrieve relevant document context
        without calling the LLM.

        Used by ATS, Skill Gap,
        Rewrite and Interview agents.
        """

        # Semantic Search
        search_result = self.search_service.search(
            question
        )

        # Build Context
        context = self._build_context(
            search_result
        )

        # Extract Sources
        sources = []

        metadatas = search_result.get(
            "metadatas",
            []
        )

        if metadatas:

            for metadata in metadatas[0]:

                sources.append(

                    {
                        "document_name":
                            metadata["document_name"],

                        "chunk_id":
                            metadata["chunk_id"],

                        "chunk_index":
                            metadata["chunk_index"]
                    }

                )
        return {

    "context": context,

    "sources": sources

    }
    # ----------------------------------------------------
    # Main RAG Pipeline
    # ----------------------------------------------------

    def answer_question(
        self,
        question: str
    ):

        retrieved = self.retrieve_context(
            question
        )

        context = retrieved["context"]

        sources = retrieved["sources"]

        prompt = RecruiterPrompt.resume_question(

            context=context,

            question=question

        )

        answer = self.llm_service.generate_answer(
            prompt
        )

        return {

            "question": question,

            "answer": answer,

            "context": context,

            "sources": sources

        }