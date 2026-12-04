"""
Gemini LLM Provider
"""

from openai import OpenAI

from backend.core.settings import settings
from backend.llm.providers.base_provider import BaseProvider


class GeminiProvider(BaseProvider):

    def __init__(self):

        self.client = OpenAI(
            api_key=settings.GEMINI_API_KEY,
            base_url=settings.GEMINI_BASE_URL
        )

    def generate_answer(self, prompt: str) -> str:

        try:

            response = self.client.chat.completions.create(
                model=settings.GEMINI_MODEL,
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

        except Exception as e:

            raise RuntimeError(
                f"Gemini API Error: {e}"
            ) from e