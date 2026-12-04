"""
LLM Service
"""

from backend.llm.providers.freellmapi_provider import FreeLLMAPIProvider
from backend.llm.providers.ollama_provider import OllamaProvider
from backend.llm.providers.gemini_provider import GeminiProvider


class LLMService:
    """
    Handles interaction with the configured LLM provider.
    """

    def __init__(self):

        self.provider = FreeLLMAPIProvider()

    def generate_answer(
        self,
        prompt: str
    ) -> str:

        return self.provider.generate_answer(prompt)
