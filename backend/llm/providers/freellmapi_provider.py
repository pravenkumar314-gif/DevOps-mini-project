"""
FreeLLMAPI Provider
"""

from openai import OpenAI
from openai import InternalServerError

from backend.core.settings import settings
from backend.llm.providers.base_provider import BaseProvider


class FreeLLMAPIProvider(BaseProvider):

    def __init__(self):

        self.client = OpenAI(
            api_key=settings.FREELLMAPI_API_KEY,
            base_url=settings.FREELLMAPI_BASE_URL
        )

    def generate_answer(self, prompt: str) -> str:

        try:

            response = self.client.chat.completions.create(
                model=settings.FREELLMAPI_MODEL,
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
                "FreeLLMAPI is temporarily unavailable."
            ) from e

        except Exception as e:

            raise RuntimeError(
                f"FreeLLMAPI Error: {e}"
            ) from e
