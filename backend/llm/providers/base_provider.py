"""
Base provider interface.
"""

from abc import ABC, abstractmethod


class BaseProvider(ABC):
    """
    Abstract base class for LLM providers.
    """

    @abstractmethod
    def generate_answer(
        self,
        prompt: str
    ) -> str:
        """
        Generate an answer from the LLM.
        """
        pass