
"""
Synthesizer Agent

Combines the results produced by multiple specialized
agents into one final response.
"""

from agents.state import AgentState
from agents.prompts.synthesizer_prompt import (
    SynthesizerPrompt
)

from backend.llm.llm_service import LLMService
from backend.utils.logger import logger


class SynthesizerAgent:
    """
    Final response generation agent.

    It does not perform retrieval.

    It does not decide which agents should run.

    It only combines the results already produced
    by the specialized agents.
    """

    def __init__(self):

        self.llm = LLMService()

    # ==================================================
    # Run
    # ==================================================

    def run(
        self,
        state: AgentState
    ) -> AgentState:
        """
        Generate the final response from agent results.
        """

        logger.info(
            "Synthesizer Agent started"
        )

        question = state.get(
            "question",
            ""
        )

        agent_results = state.get(
            "agent_results",
            []
        )

        if not question:

            raise ValueError(
                "Synthesizer requires a question."
            )

        if not agent_results:

            raise ValueError(
                "Synthesizer requires agent results."
            )

        # ----------------------------------------------
        # Build Prompt
        # ----------------------------------------------

        prompt = SynthesizerPrompt.generate(
            question=question,
            agent_results=agent_results
        )

        # ----------------------------------------------
        # Generate Final Answer
        # ----------------------------------------------

        answer = self.llm.generate_answer(
            prompt
        )

        if not answer:

            raise ValueError(
                "Synthesizer failed to generate an answer."
            )

        # ----------------------------------------------
        # Update State
        # ----------------------------------------------

        state["final_answer"] = answer

        logger.info(
            "Synthesizer Agent completed"
        )

        return state
