"""
Job Description Agent

Answers questions about the uploaded
Job Description.
"""

from agents.base_agent import BaseAgent

from backend.core.settings import settings
from backend.services.rag_service import RAGService
from backend.utils.logger import logger


logger.info("=" * 60)
logger.info("JD Agent Loaded")


class JDAgent(BaseAgent):
    """
    Job Description Question Answering Agent.
    """

    def __init__(self):

        super().__init__()

        self.rag = RAGService(
            settings.JD_COLLECTION
        )

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Answer questions using the
        uploaded Job Description.
        """

        logger.info("JD Agent Started")
        logger.info(state)

        question = state["question"]

        # ---------------------------------------
        # Retrieve Context
        # ---------------------------------------

        result = self.rag.answer_question(
            question
        )

        # ---------------------------------------
        # Update State
        # ---------------------------------------

        state["jd_context"] = result["context"]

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

        logger.info("JD Agent Completed")
        logger.info("=" * 60)

        return state