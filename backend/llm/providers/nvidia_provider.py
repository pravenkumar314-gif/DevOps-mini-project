"""
NVIDIA LLM Provider
"""

from openai import OpenAI
from openai import APIStatusError
from openai import InternalServerError


from backend.core.settings import settings
from backend.llm.providers.base_provider import BaseProvider
from backend.utils.exceptions import (
    LLMServiceError
)


class NVIDIAProvider(BaseProvider):

    def __init__(self):
        self.client = OpenAI(
            api_key=settings.NVIDIA_API_KEY,
            base_url=settings.NVIDIA_BASE_URL
        )

    def generate_answer(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model=settings.NVIDIA_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.2,
                max_tokens=1024
            )

            return response.choices[0].message.content

        except InternalServerError as e:
            raise RuntimeError(
                "NVIDIA API is temporarily unavailable or the free-tier request limit has been reached."
            ) from e

        except Exception as e:
            raise RuntimeError(f"NVIDIA API Error: {e}") from e