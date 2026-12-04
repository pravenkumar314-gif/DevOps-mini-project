"""
3PigeonAI - Rewrite Agent

Responsibilities:

    1. Retrieve resume context.
    2. Retrieve job description context.
    3. Read ATS analysis.
    4. Read skill-gap analysis.
    5. Generate an improved resume.
    6. Preserve workflow state and sources.
"""

import time

from agents.base_agent import BaseAgent
from agents.utils.agent_context import AgentContext
from agents.prompts.rewrite_prompt import RewritePrompt

from backend.core.settings import settings
from backend.services.rag_service import RAGService
from backend.utils.logger import logger


class RewriteAgent(BaseAgent):
    """
    Resume Rewrite Agent.

    Uses the resume, job description, ATS analysis,
    and skill-gap analysis to improve the resume
    without inventing unsupported information.
    """

    def __init__(self):

        logger.info("=" * 60)
        logger.info("Creating RewriteAgent...")

        super().__init__()

        # ---------------------------------------
        # Resume Retrieval
        # ---------------------------------------

        self.resume_rag = RAGService(
            settings.RESUME_COLLECTION
        )

        # ---------------------------------------
        # Job Description Retrieval
        # ---------------------------------------

        self.jd_rag = RAGService(
            settings.JD_COLLECTION
        )

        logger.info("RewriteAgent created")
        logger.info("=" * 60)

    # =====================================================
    # Main Execution
    # =====================================================

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Rewrite the uploaded resume.

        Reads:

            state["question"]
            ATS result
            Skill Gap result

        Writes:

            state["rewrite_result"]
            state["final_answer"]
            state["resume_context"]
            state["jd_context"]
            state["sources"]

        Returns:

            Updated workflow state.
        """

        start_time = time.perf_counter()

        logger.info("=" * 60)
        logger.info("Rewrite Agent Started")

        # =================================================
        # Validate State
        # =================================================

        if not isinstance(state, dict):

            raise TypeError(
                "Rewrite Agent requires state "
                "to be a dictionary."
            )

        question = state.get(
            "question",
            ""
        ).strip()

        if not question:

            raise ValueError(
                "Rewrite Agent requires a question."
            )

        logger.info(
            "Rewrite Question: %s",
            question
        )

        # =================================================
        # Step 1 - Retrieve Resume Context
        # =================================================

        logger.info(
            "Retrieving resume context..."
        )

        resume_start = time.perf_counter()

        resume_result = (
            self.resume_rag.retrieve_context(
                question
            )
        )

        resume_time = (
            time.perf_counter()
            - resume_start
        )

        resume_context = resume_result.get(
            "context",
            ""
        )

        resume_sources = resume_result.get(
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

        if not resume_context:

            raise ValueError(
                "No resume context was retrieved "
                "for rewrite."
            )

        # =================================================
        # Step 2 - Retrieve JD Context
        # =================================================

        logger.info(
            "Retrieving job description context..."
        )

        jd_start = time.perf_counter()

        jd_result = (
            self.jd_rag.retrieve_context(
                question
            )
        )

        jd_time = (
            time.perf_counter()
            - jd_start
        )

        jd_context = jd_result.get(
            "context",
            ""
        )

        jd_sources = jd_result.get(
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

        if not jd_context:

            raise ValueError(
                "No job description context was retrieved "
                "for rewrite."
            )

        # =================================================
        # Step 3 - Retrieve ATS Result
        # =================================================

        logger.info(
            "Retrieving previous ATS analysis..."
        )

        ats_result = AgentContext.get_answer(
            state,
            "ats"
        )

        if ats_result:

            logger.info(
                "ATS analysis retrieved successfully"
            )

        else:

            logger.warning(
                "ATS analysis was not found. "
                "Rewrite will continue without ATS analysis."
            )

        # =================================================
        # Step 4 - Retrieve Skill Gap Result
        # =================================================

        logger.info(
            "Retrieving previous Skill Gap analysis..."
        )

        skill_gap_result = AgentContext.get_answer(
            state,
            "skill_gap"
        )

        if skill_gap_result:

            logger.info(
                "Skill Gap analysis retrieved successfully"
            )

        else:

            logger.warning(
                "Skill Gap analysis was not found. "
                "Rewrite will continue without it."
            )

        # =================================================
        # Step 5 - Build Prompt
        # =================================================

        logger.info(
            "Building Rewrite prompt..."
        )

        prompt_start = time.perf_counter()

        prompt = RewritePrompt.generate(
            resume_context=resume_context,
            jd_context=jd_context,
            question=question,
            ats_result=ats_result,
            skill_gap_result=skill_gap_result
        )

        prompt_time = (
            time.perf_counter()
            - prompt_start
        )

        logger.info(
            "Rewrite prompt built in %.2f seconds",
            prompt_time
        )

        # =================================================
        # Step 6 - Generate Rewrite
        # =================================================

        logger.info(
            "Generating rewritten resume..."
        )

        llm_start = time.perf_counter()

        answer = self.llm.generate_answer(
            prompt
        )

        llm_time = (
            time.perf_counter()
            - llm_start
        )

        logger.info(
            "Rewrite generation completed in %.2f seconds",
            llm_time
        )

        if not answer:

            raise RuntimeError(
                "Rewrite Agent received an empty "
                "response from the LLM."
            )

        logger.info(
            "Rewrite answer length: %d characters",
            len(answer)
        )

        # =================================================
        # Step 7 - Merge Sources
        # =================================================

        existing_sources = state.get(
            "sources",
            []
        )

        sources = self._merge_sources(
            existing_sources,
            resume_sources,
            jd_sources
        )

        logger.info(
            "Total unique sources: %d",
            len(sources)
        )

        # =================================================
        # Step 8 - Update State
        # =================================================

        state["resume_context"] = (
            resume_context
        )

        state["jd_context"] = (
            jd_context
        )

        state["sources"] = sources

        state["rewrite_result"] = answer

        state["final_answer"] = answer

        # =================================================
        # Step 9 - Completion Logging
        # =================================================

        total_time = (
            time.perf_counter()
            - start_time
        )

        logger.info(
            "Rewrite Agent Completed"
        )

        logger.info(
            "Total Rewrite Agent execution time: %.2f seconds",
            total_time
        )

        logger.info("=" * 60)

        return state

    # =====================================================
    # Source Deduplication
    # =====================================================

    @staticmethod
    def _merge_sources(
        *source_lists
    ) -> list:
        """
        Merge source lists and remove duplicates.
        """

        merged = []

        seen = set()

        for sources in source_lists:

            for source in sources or []:

                if isinstance(source, dict):

                    key = (
                        source.get(
                            "document_name"
                        ),
                        source.get(
                            "chunk_id"
                        )
                    )

                else:

                    key = str(source)

                if key in seen:

                    continue

                seen.add(key)

                merged.append(
                    source
                )

        return merged
