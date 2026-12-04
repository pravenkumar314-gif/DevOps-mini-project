"""
Planner Agent

Determines which existing agents should execute
for a user's request.

The planner does NOT perform analysis.

It only creates the execution plan.

Available agents:

    resume
    jd
    ats
    skill_gap
    rewrite
    interview
"""

import re

from backend.utils.logger import logger


class PlannerAgent:
    """
    Creates a deterministic execution plan from
    the user's question.
    """

    # --------------------------------------------------
    # Agent execution order
    # --------------------------------------------------

    AGENT_ORDER = [
        "resume",
        "jd",
        "ats",
        "skill_gap",
        "rewrite",
        "interview",
    ]

    def __init__(self):

        logger.info("Creating PlannerAgent...")

        logger.info(
            "PlannerAgent created"
        )

    # --------------------------------------------------
    # Main Planner
    # --------------------------------------------------

    def run(
        self,
        state: dict
    ) -> dict:
        """
        Analyze the question and create
        the execution plan.
        """

        question = state.get(
            "question",
            ""
        )

        logger.info("=" * 60)

        logger.info(
            "Planner started"
        )

        logger.info(
            "Question: %s",
            question
        )

        # ----------------------------------------------
        # Normalize question
        # ----------------------------------------------

        normalized_question = (
            question.lower()
            .strip()
        )

        # ----------------------------------------------
        # Determine requested agents
        # ----------------------------------------------

        requested_agents = (
            self._detect_requested_agents(
                normalized_question
            )
        )

        # ----------------------------------------------
        # Resume and JD are required for
        # all recruiter analysis
        # ----------------------------------------------

        plan = [
            "resume",
            "jd",
        ]

        # ----------------------------------------------
        # Add specialized agents in the
        # correct dependency order
        # ----------------------------------------------

        for agent in self.AGENT_ORDER:

            if agent in (
                "resume",
                "jd",
            ):
                continue

            if agent in requested_agents:

                plan.append(
                    agent
                )

        # ----------------------------------------------
        # Save execution plan
        # ----------------------------------------------

        state["execution_plan"] = plan

        state["current_agent_index"] = 0

        state["current_agent"] = None

        logger.info(
            "Execution Plan: %s",
            plan
        )

        logger.info(
            "Planner completed"
        )

        logger.info("=" * 60)

        return state

    # --------------------------------------------------
    # Detect Requested Agents
    # --------------------------------------------------

    def _detect_requested_agents(
        self,
        question: str
    ) -> set:
        """
        Detect which specialized agents are
        required by the user's request.
        """

        requested = set()

        # =================================================
        # ATS
        # =================================================

        ats_patterns = [

            r"\bats\b",

            r"ats score",

            r"applicant tracking",

            r"resume score",

            r"match score",

            r"matching score",

            r"how well.*resume",

            r"how well.*fit",

            r"fit.*job",

            r"match.*job",

            r"match.*description",

            r"analy[sz]e.*resume.*job",

            r"compare.*resume.*job",

            r"resume.*against.*job",

        ]

        if self._matches_any(
            question,
            ats_patterns
        ):

            requested.add(
                "ats"
            )

        # =================================================
        # SKILL GAP
        # =================================================

        skill_gap_patterns = [

            r"skill gap",

            r"skill gaps",

            r"missing skill",

            r"missing skills",

            r"skills.*missing",

            r"lack.*skill",

            r"lacking.*skill",

            r"gap.*between",

            r"what.*skills.*need",

            r"skills.*need.*learn",

            r"skills.*need.*improve",

        ]

        if self._matches_any(
            question,
            skill_gap_patterns
        ):

            requested.add(
                "skill_gap"
            )

        # =================================================
        # REWRITE
        # =================================================

        rewrite_patterns = [

            r"improve.*resume",

            r"improve.*cv",

            r"rewrite.*resume",

            r"rewrite.*cv",

            r"update.*resume",

            r"optimi[sz]e.*resume",

            r"resume.*improvement",

            r"resume.*improvements",

            r"resume.*better",

            r"make.*resume.*better",

            r"tailor.*resume",

            r"customi[sz]e.*resume",

            r"modify.*resume",

        ]

        if self._matches_any(
            question,
            rewrite_patterns
        ):

            requested.add(
                "rewrite"
            )

        # =================================================
        # INTERVIEW
        # =================================================

        interview_patterns = [

            r"interview question",

            r"interview questions",

            r"prepare.*interview",

            r"interview preparation",

            r"prepare.*for.*interview",

            r"mock interview",

            r"interview.*question",

        ]

        if self._matches_any(
            question,
            interview_patterns
        ):

            requested.add(
                "interview"
            )

        # =================================================
        # Important dependency rules
        # =================================================

        # Rewrite depends on ATS + Skill Gap.
        if "rewrite" in requested:

            requested.add(
                "ats"
            )

            requested.add(
                "skill_gap"
            )

        # Interview depends on Skill Gap.
        if "interview" in requested:

            requested.add(
                "skill_gap"
            )

        return requested

    # --------------------------------------------------
    # Pattern Matching
    # --------------------------------------------------

    @staticmethod
    def _matches_any(
        question: str,
        patterns: list
    ) -> bool:
        """
        Return True if any regex pattern
        matches the question.
        """

        for pattern in patterns:

            if re.search(
                pattern,
                question
            ):

                return True

        return False
