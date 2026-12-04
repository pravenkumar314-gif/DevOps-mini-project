"""
Health Check API
"""

from fastapi import APIRouter

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():

    return {
        "status": "healthy",
        "backend": "running",
        "vector_db": "connected",
        "llm": "configured"
    }