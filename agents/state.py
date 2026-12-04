"""
Shared Agent State

Central state object used by the complete
3PigeonAI agent workflow.
"""

from typing import Any, TypedDict


class AgentState(TypedDict, total=False):

    # ==================================================
    # User Input
    # ==================================================

    question: str

    # ==================================================
    # Planner
    # ==================================================

    intent: str

    required_documents: list[str]

    selected_agents: list[str]

    execution_plan: list[str]

    current_agent: str

    current_agent_index: int

    # ==================================================
    # Agent Results
    # ==================================================

    agent_results: list[dict[str, Any]]
    previous_results: list[dict[str, Any]]

    # ==================================================
    # Retrieved Context
    # ==================================================

    resume_context: str

    jd_context: str

    # ==================================================
    # Final Response
    # ==================================================

    final_answer: str

    sources: list[dict[str, Any]]

    # ==================================================
    # Error
    # ==================================================

    error: str