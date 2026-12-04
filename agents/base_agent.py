"""
Base Agent

Shared functionality for all AI agents.
"""

from backend.llm.llm_service import LLMService


class BaseAgent:
    """
    Base class for all AI agents.

    Provides common services that most
    agents require.
    """

    def __init__(self):

        self.llm = LLMService()

