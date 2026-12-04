import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))

from backend.services.rag_service import RAGService
from backend.core.settings import settings

rag = RAGService(
    settings.RESUME_COLLECTION
)

response = rag.answer_question(
    "Summarize the resume."
)
print(response["answer"])
