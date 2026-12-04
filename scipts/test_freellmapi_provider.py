
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from backend.llm.providers.freellmapi_provider import FreeLLMAPIProvider


provider = FreeLLMAPIProvider()

answer = provider.generate_answer(
    "Explain RAG in one simple sentence."
)

print(answer)
