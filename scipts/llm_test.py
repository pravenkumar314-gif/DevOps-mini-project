import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))

from backend.llm.llm_service import LLMService

llm = LLMService()

answer = llm.generate_answer(
    "Say hello from NVIDIA DeepSeek."
)

print(answer)