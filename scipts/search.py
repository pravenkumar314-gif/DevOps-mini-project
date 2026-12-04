import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

sys.path.append(str(PROJECT_ROOT))
from backend.services.search_service import SearchService

search = SearchService()

result = search.search(
    "Python backend developer"
)

print(result)