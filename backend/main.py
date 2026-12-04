from fastapi import FastAPI

from backend.api.health import router as health_router
from backend.api.documents import router as document_router
from backend.api import rag
from backend.core.settings import settings
from backend.api import jd
from backend.api.health import router as health_router
from backend.api.recruiter import router as recruiter_router
app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.APP_VERSION
)

app.include_router(
    health_router
)

app.include_router(
    document_router
)
app.include_router(health_router)
app.include_router(rag.router)
app.include_router(jd.router)
app.include_router(recruiter_router)