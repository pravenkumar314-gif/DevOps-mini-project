import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from backend.vectorstore.chroma_service import ChromaService

db = ChromaService()

print(db.count())