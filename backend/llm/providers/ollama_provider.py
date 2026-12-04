"""
Ollama LLM Provider
"""

import ollama

from backend.core.settings import settings
from backend.llm.providers.base_provider import BaseProvider


class OllamaProvider(BaseProvider):

    def __init__(self):
        self.model = settings.OLLAMA_MODEL
        self.host = settings.OLLAMA_BASE_URL

    def generate_answer(self, prompt: str) -> str:

        try:
            client = ollama.Client(host=self.host)

            response = client.chat(
                model=self.model,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                think=False,
                options={
                    "temperature": 0.2,
                    "num_predict": 1024
                }
            )

            content = response.message.content

            if not content or not content.strip():
                raise RuntimeError(
                    "Ollama returned an empty response."
                )

            return content.strip()

        except Exception as e:
            raise RuntimeError(
                f"Ollama API Error: {e}"
            ) from e