"""
3PigeonAI - Skill Gap Agent

Responsibilities:
    1. Retrieve resume context.
    2. Retrieve job description context.
    3. Read the previous ATS analysis.
    4. Compare resume requirements against the JD.
    5. Generate a structured skill-gap analysis.
    6. Preserve and update workflow state.
"""

import time

from backend.core.settings import settings
from backend.llm.llm_service import LLMService
from backend.services.rag_service import RAGService
from backend.utils.logger import logger

from agents.utils.agent_context import AgentContext
from agents.prompts.skill_gap_prompt import SkillGapPrompt


class SkillGapAgent:
    """
    Production Skill Gap Agent.

    Compares the candidate resume with the job description
    and identifies missing or insufficient skills.
    """

    def __init__(self):

        logger.info("=" * 60)
        logger.info("Creating SkillGapAgent...")

        self.resume_rag = RAGService(
            settings.RESUME_COLLECTION
        )

        self.jd_rag = RAGService(
            settings.JD_COLLECTION
        )

        self.llm = LLMService()

        logger.info("SkillGapAgent created")
        logger.info("=" * 60)

    # =====================================================
    # Main Execution
    # =====================================================

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Execute skill-gap analysis.

        Reads:
            state["question"]
            previous ATS result

        Writes:
            state["skill_gap_result"]
            state["final_answer"]
            state["sources"]
            state["resume_context"]
            state["jd_context"]

        Returns:
            Updated workflow state.
        """

        start_time = time.perf_counter()

        logger.info("=" * 60)
        logger.info("Skill Gap Agent Started")

        # =================================================
        # Validate State
        # =================================================

        if not isinstance(state, dict):
            raise TypeError(
                "Skill Gap Agent requires state to be a dictionary."
            )

        question = state.get(
            "question",
            ""
        ).strip()

        if not question:
            raise ValueError(
                "Skill Gap Agent requires a question."
            )

        logger.info(
            "Skill Gap Question: %s",
            question
        )

        # =================================================
        # Step 1 - Retrieve Resume
        # =================================================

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

        # =================================================
        # Step 2 - Retrieve JD
        # =================================================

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

        # =================================================
        # Step 3 - Validate Context
        # =================================================

        if not resume_context:
            raise ValueError(
                "No resume context was retrieved "
                "for skill-gap analysis."
            )

        if not jd_context:
            raise ValueError(
                "No job description context was retrieved "
                "for skill-gap analysis."
            )

        # =================================================
        # Step 4 - Read Previous ATS Result
        # =================================================

        logger.info(
            "Retrieving previous ATS analysis..."
        )

        ats_result = AgentContext.get_answer(
            state,
            "ats"
        )

        if not ats_result:
            logger.warning(
                "No previous ATS result found. "
                "Skill Gap Agent will continue without it."
            )

        else:
            logger.info(
                "Previous ATS analysis retrieved."
            )

        # =================================================
        # Step 5 - Build Prompt
        # =================================================

        logger.info(
            "Building Skill Gap prompt..."
        )

        prompt_start = time.perf_counter()

        prompt = SkillGapPrompt.generate(
            resume_context=resume_context,
            jd_context=jd_context,
            question=question,
            ats_result=ats_result
        )

        prompt_time = (
            time.perf_counter() -
            prompt_start
        )

        logger.info(
            "Skill Gap prompt built in %.2f seconds",
            prompt_time
        )

        # =================================================
        # Step 6 - Generate Analysis
        # =================================================

        logger.info(
            "Generating Skill Gap analysis..."
        )

        llm_start = time.perf_counter()

        answer = self.llm.generate_answer(
            prompt
        )

        llm_time = (
            time.perf_counter() -
            llm_start
        )

        if not answer:
            raise RuntimeError(
                "Skill Gap Agent received an empty "
                "response from the LLM."
            )

        logger.info(
            "Skill Gap analysis generated in %.2f seconds",
            llm_time
        )

        logger.info(
            "Skill Gap answer length: %d characters",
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
        # Step 8 - Store Named Result
        # =================================================

        state["skill_gap_result"] = answer

        state["resume_context"] = (
            resume_context
        )

        state["jd_context"] = (
            jd_context
        )

        state["sources"] = sources

        state["final_answer"] = answer

        # =================================================
        # Completion
        # =================================================

        total_time = (
            time.perf_counter() -
            start_time
        )

        logger.info(
            "Skill Gap Agent Completed"
        )

        logger.info(
            "Total Skill Gap Agent execution time: %.2f seconds",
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
