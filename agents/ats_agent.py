"""
3PigeonAI - ATS Agent

Responsible for evaluating how well a candidate's
resume matches a job description.

Workflow:

    Resume Collection
          ↓
    Resume Context
          +
    JD Collection
          ↓
    JD Context
          ↓
      ATS Prompt
          ↓
        LLM
          ↓
     ATS Evaluation
"""

import time

from agents.base_agent import BaseAgent

from backend.core.settings import settings
from backend.services.rag_service import RAGService
from backend.utils.logger import logger

from agents.prompts.ats_prompt import ATSPrompt


# ============================================================
# Agent Initialization
# ============================================================

logger.info("=" * 60)
logger.info("ATS Agent Loaded")
logger.info("=" * 60)


class ATSAgent(BaseAgent):
    """
    ATS Evaluation Agent.

    Compares the uploaded resume against the
    uploaded job description.
    """

    def __init__(self):
        """
        Initialize the ATS agent.
        """

        start_time = time.perf_counter()

        logger.info("Creating ATSAgent...")

        super().__init__()

        # ----------------------------------------------------
        # Resume RAG
        # ----------------------------------------------------

        logger.info(
            "Initializing Resume RAGService: %s",
            settings.RESUME_COLLECTION
        )

        self.resume_rag = RAGService(
            settings.RESUME_COLLECTION
        )

        # ----------------------------------------------------
        # Job Description RAG
        # ----------------------------------------------------

        logger.info(
            "Initializing JD RAGService: %s",
            settings.JD_COLLECTION
        )

        self.jd_rag = RAGService(
            settings.JD_COLLECTION
        )

        elapsed = time.perf_counter() - start_time

        logger.info(
            "ATSAgent created in %.2f seconds",
            elapsed
        )

        logger.info("=" * 60)

    # ========================================================
    # Run ATS Evaluation
    # ========================================================

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Perform ATS evaluation.

        Reads:
            state["question"]

        Writes:
            state["ats_result"]
            state["final_answer"]
            state["sources"]
            state["resume_context"]
            state["jd_context"]
        """

        start_time = time.perf_counter()

        logger.info("=" * 60)
        logger.info("ATS Agent Started")

        # ----------------------------------------------------
        # Validate State
        # ----------------------------------------------------

        question = state.get(
            "question",
            ""
        ).strip()

        if not question:
            raise ValueError(
                "ATS Agent requires a question."
            )

        logger.info(
            "ATS Question: %s",
            question
        )

        # ====================================================
        # Step 1 - Retrieve Resume Context
        # ====================================================

        logger.info(
            "Retrieving resume context..."
        )

        resume_start = time.perf_counter()

        resume_data = (
            self.resume_rag.retrieve_context(
                "Summarize the candidate resume "
                "including skills, experience, education, "
                "projects and technologies."
            )
        )

        resume_time = (
            time.perf_counter() -
            resume_start
        )

        resume_context = resume_data.get(
            "context",
            ""
        )

        resume_sources = resume_data.get(
            "sources",
            []
        )

        logger.info(
            "Resume retrieval completed in %.2f seconds",
            resume_time
        )

        logger.info(
            "Resume context length: %d characters",
            len(resume_context)
        )

        logger.info(
            "Resume sources retrieved: %d",
            len(resume_sources)
        )

        # ====================================================
        # Step 2 - Retrieve Job Description Context
        # ====================================================

        logger.info(
            "Retrieving job description context..."
        )

        jd_start = time.perf_counter()

        jd_data = (
            self.jd_rag.retrieve_context(
                "Summarize the job description "
                "including required skills, qualifications, "
                "experience, responsibilities and technologies."
            )
        )

        jd_time = (
            time.perf_counter() -
            jd_start
        )

        jd_context = jd_data.get(
            "context",
            ""
        )

        jd_sources = jd_data.get(
            "sources",
            []
        )

        logger.info(
            "JD retrieval completed in %.2f seconds",
            jd_time
        )

        logger.info(
            "JD context length: %d characters",
            len(jd_context)
        )

        logger.info(
            "JD sources retrieved: %d",
            len(jd_sources)
        )

        # ====================================================
        # Step 3 - Validate Retrieved Context
        # ====================================================

        if not resume_context:
            raise ValueError(
                "No resume context was retrieved "
                "for ATS evaluation."
            )

        if not jd_context:
            raise ValueError(
                "No job description context was retrieved "
                "for ATS evaluation."
            )

        # ====================================================
        # Step 4 - Build ATS Prompt
        # ====================================================

        logger.info(
            "Building ATS evaluation prompt..."
        )

        prompt_start = time.perf_counter()

        prompt = ATSPrompt.generate(
            resume_context=resume_context,
            jd_context=jd_context,
            question=question
        )

        prompt_time = (
            time.perf_counter() -
            prompt_start
        )

        logger.info(
            "ATS prompt created in %.2f seconds",
            prompt_time
        )

        logger.info(
            "ATS prompt length: %d characters",
            len(prompt)
        )

        # ====================================================
        # Step 5 - Generate ATS Evaluation
        # ====================================================

        logger.info(
            "Sending ATS prompt to LLM..."
        )

        llm_start = time.perf_counter()

        answer = self.llm.generate_answer(
            prompt
        )

        llm_time = (
            time.perf_counter() -
            llm_start
        )

        logger.info(
            "ATS LLM response received in %.2f seconds",
            llm_time
        )

        if not answer:
            raise RuntimeError(
                "ATS Agent received an empty response "
                "from the LLM."
            )

        logger.info(
            "ATS answer length: %d characters",
            len(answer)
        )

        # ====================================================
        # Step 6 - Merge Sources
        # ====================================================

        sources = (
            resume_sources +
            jd_sources
        )

        logger.info(
            "Total ATS sources: %d",
            len(sources)
        )

        # ====================================================
        # Step 7 - Store ATS Result
        # ====================================================

        ats_result = {
            "agent": "ats",
            "answer": answer,
            "sources": sources,
        }

        state["ats_result"] = ats_result

        # ----------------------------------------------------
        # Store contexts
        # ----------------------------------------------------

        state["resume_context"] = (
            resume_context
        )

        state["jd_context"] = (
            jd_context
        )

        # ----------------------------------------------------
        # Preserve final answer
        # ----------------------------------------------------

        state["final_answer"] = answer

        # ----------------------------------------------------
        # Preserve sources
        # ----------------------------------------------------

        state["sources"] = sources

        # ====================================================
        # Completion Logging
        # ====================================================

        elapsed = (
            time.perf_counter() -
            start_time
        )

        logger.info(
            "ATS Agent Completed"
        )

        logger.info(
            "ATS Agent total execution time: %.2f seconds",
            elapsed
        )

        logger.info("=" * 60)

        return state
