"""
Resume Agent

Uses the RAG pipeline to answer
resume-related questions.
"""

from agents.base_agent import BaseAgent
from backend.core.settings import settings

from backend.services.rag_service import RAGService
from backend.utils.logger import logger


logger.info("=" * 60)
logger.info("Resume Agent Started")


class ResumeAgent(BaseAgent):
    """
    Resume Question Answering Agent.
    """

    def __init__(self):

        super().__init__()

        self.rag = RAGService(
                settings.RESUME_COLLECTION
            )

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Execute resume analysis.
        """

        logger.info("Resume Agent Started")
        logger.info(state)

        question = state["question"]

        result = self.rag.answer_question(
            question
        )

        state["resume_context"] = result["context"]

        state["final_answer"] = result["answer"]

        state["sources"] = result["sources"]

        logger.info(
            "Retrieved Sources: %d",
            len(result["sources"])
        )

        logger.info(
            "Answer Length: %d",
            len(result["answer"])
        )

        logger.info("Resume Agent Completed")
        logger.info("=" * 60)

        return state