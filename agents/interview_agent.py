"""
3PigeonAI - Interview Agent

Responsibilities:

    1. Retrieve resume context.
    2. Retrieve job description context.
    3. Read ATS analysis.
    4. Read skill-gap analysis.
    5. Read rewritten-resume analysis.
    6. Generate interview preparation content.
    7. Preserve workflow state and sources.
"""

import time

from agents.base_agent import BaseAgent
from agents.utils.agent_context import AgentContext
from agents.prompts.interview_prompt import InterviewPrompt

from backend.core.settings import settings
from backend.services.rag_service import RAGService
from backend.utils.logger import logger


class InterviewAgent(BaseAgent):
    """
    Interview Question Generator.

    Generates interview questions based on:

        - Resume
        - Job Description
        - ATS analysis
        - Skill-gap analysis
        - Resume rewrite analysis
    """

    def __init__(self):

        logger.info("=" * 60)
        logger.info("Creating InterviewAgent...")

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

        logger.info(
            "InterviewAgent created"
        )

        logger.info("=" * 60)

    # =====================================================
    # Main Execution
    # =====================================================

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Generate interview preparation content.

        Reads:

            state["question"]
            ATS result
            Skill Gap result
            Rewrite result

        Writes:

            state["interview_result"]
            state["final_answer"]
            state["resume_context"]
            state["jd_context"]
            state["sources"]

        Returns:

            Updated workflow state.
        """

        start_time = time.perf_counter()

        logger.info("=" * 60)
        logger.info(
            "Interview Agent Started"
        )

        # =================================================
        # Validate State
        # =================================================

        if not isinstance(state, dict):

            raise TypeError(
                "Interview Agent requires state "
                "to be a dictionary."
            )

        question = state.get(
            "question",
            ""
        ).strip()

        if not question:

            raise ValueError(
                "Interview Agent requires a question."
            )

        logger.info(
            "Interview Question: %s",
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
                "for interview preparation."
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
                "for interview preparation."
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
                "ATS analysis retrieved successfully."
            )

        else:

            logger.warning(
                "ATS analysis not found. "
                "Interview Agent will continue without it."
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
                "Skill Gap analysis retrieved successfully."
            )

        else:

            logger.warning(
                "Skill Gap analysis not found. "
                "Interview Agent will continue without it."
            )

        # =================================================
        # Step 5 - Retrieve Rewrite Result
        # =================================================

        logger.info(
            "Retrieving previous Rewrite result..."
        )

        rewrite_result = AgentContext.get_answer(
            state,
            "rewrite"
        )

        if rewrite_result:

            logger.info(
                "Rewrite result retrieved successfully."
            )

        else:

            logger.warning(
                "Rewrite result not found. "
                "Interview Agent will continue without it."
            )

        # =================================================
        # Step 6 - Build Interview Prompt
        # =================================================

        logger.info(
            "Building Interview prompt..."
        )

        prompt_start = time.perf_counter()

        prompt = InterviewPrompt.generate(
            resume_context=resume_context,
            jd_context=jd_context,
            question=question,
            ats_result=ats_result,
            skill_gap_result=skill_gap_result,
            rewrite_result=rewrite_result
        )

        prompt_time = (
            time.perf_counter()
            - prompt_start
        )

        logger.info(
            "Interview prompt built in %.2f seconds",
            prompt_time
        )

        # =================================================
        # Step 7 - Generate Interview Preparation
        # =================================================

        logger.info(
            "Generating interview preparation..."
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
            "Interview generation completed in %.2f seconds",
            llm_time
        )

        if not answer:

            raise RuntimeError(
                "Interview Agent received an empty "
                "response from the LLM."
            )

        logger.info(
            "Interview answer length: %d characters",
            len(answer)
        )

        # =================================================
        # Step 8 - Merge Sources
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
        # Step 9 - Update State
        # =================================================

        state["resume_context"] = (
            resume_context
        )

        state["jd_context"] = (
            jd_context
        )

        state["sources"] = sources

        state["interview_result"] = (
            answer
        )

        state["final_answer"] = (
            answer
        )

        # =================================================
        # Step 10 - Completion Logging
        # =================================================

        total_time = (
            time.perf_counter()
            - start_time
        )

        logger.info(
            "Interview Agent Completed"
        )

        logger.info(
            "Total Interview Agent execution time: %.2f seconds",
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
