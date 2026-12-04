"""
Recruiter Platform API Router.

Provides endpoints for:
- Candidate PDF resume uploads & structured extraction
- Workspace upload syncing
- Skill-based candidate search & filtering
- Job Description creation (form & PDF upload)
- Resume-to-job matching, scoring, and ranking
- Shortlisted / Rejected dashboard & manual status overrides
- Persistent job application & matching history
"""

from typing import Optional

from fastapi import APIRouter, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse

from backend.schemas.recruiter_schema import (
    JobCreateRequest,
    ScreenJobRequest,
    StatusUpdateRequest,
)
from backend.services.recruiter_service import RecruiterService
from backend.services.report_generator import (
    DEFAULT_DOCX_PATH,
    DEFAULT_HTML_PATH,
    DEFAULT_PDF_PATH,
    generate_project_report,
)
from backend.utils.logger import logger


router = APIRouter(
    prefix="/recruiter",
    tags=["Recruiter Platform"],
)

_service: Optional[RecruiterService] = None


def get_recruiter_service() -> RecruiterService:
    global _service
    if _service is None:
        _service = RecruiterService()
    return _service


# ------------------------------------------------------------------
# Candidates (PDF Upload, Extraction, Search, Delete)
# ------------------------------------------------------------------


@router.post("/candidates/upload")
async def upload_candidate_resumes(
    files: list[UploadFile] = File(...),
    job_id: Optional[int] = Query(default=None),
):
    """Upload one or multiple candidate resumes in PDF format and extract profiles."""
    if not files:
        raise HTTPException(status_code=400, detail="Please upload at least one PDF resume.")

    try:
        payloads: list[tuple[str, bytes]] = []
        for upload in files:
            content = await upload.read()
            payloads.append((upload.filename or "resume.pdf", content))

        service = get_recruiter_service()
        result = service.upload_candidates(payloads, job_id=job_id)
        if result["uploaded_count"] == 0 and result["errors"]:
            raise HTTPException(
                status_code=400,
                detail=result["errors"][0]["error"],
            )
        return {"success": True, **result}
    except HTTPException:
        raise
    except Exception as error:
        logger.exception("Candidate upload failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/candidates/sync-existing")
def sync_existing_workspace_uploads():
    """Import existing uploaded resumes and JDs from data/uploads into the recruitment pool."""
    try:
        service = get_recruiter_service()
        result = service.sync_existing_workspace_uploads()
        return {"success": True, **result}
    except Exception as error:
        logger.exception("Sync existing uploads failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/candidates")
def list_and_search_candidates(
    skills: str = Query(default="", description="Comma-separated required skills"),
    match_mode: str = Query(default="all", pattern="^(all|any)$"),
    q: str = Query(default="", description="Free-text search"),
    min_experience: float = Query(default=0.0, ge=0.0),
    job_id: Optional[int] = Query(default=None),
    status: str = Query(default="All"),
    min_score: Optional[float] = Query(default=None, ge=0.0, le=100.0),
):
    """Search and filter candidates by extracted skills, text, experience, and screening status."""
    try:
        skill_list = [s.strip() for s in skills.split(",") if s.strip()] if skills else []
        service = get_recruiter_service()
        result = service.search_candidates(
            skills=skill_list,
            match_mode=match_mode,
            query=q,
            min_experience=min_experience,
            job_id=job_id,
            status=status,
            min_score=min_score,
        )
        return {"success": True, **result}
    except Exception as error:
        logger.exception("Candidate search failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/candidates/{candidate_id}")
def get_candidate(candidate_id: int):
    service = get_recruiter_service()
    candidate = service.db.get_candidate(candidate_id, include_vectors=False)
    if not candidate:
        raise HTTPException(status_code=404, detail=f"Candidate #{candidate_id} not found.")
    return {"success": True, "candidate": candidate}


@router.delete("/candidates/{candidate_id}")
def delete_candidate(candidate_id: int):
    service = get_recruiter_service()
    deleted = service.db.delete_candidate(candidate_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Candidate #{candidate_id} not found.")
    return {"success": True, "deleted_id": candidate_id}


# ------------------------------------------------------------------
# Job Descriptions (Create, Upload PDF/DOCX, List, Delete)
# ------------------------------------------------------------------


@router.post("/jobs")
def create_job(request: JobCreateRequest):
    """Create a structured job description with required skills and screening criteria."""
    try:
        service = get_recruiter_service()
        job = service.create_job(request.model_dump())
        return {"success": True, "job": job}
    except Exception as error:
        logger.exception("Job creation failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/jobs/upload")
async def upload_job_description_pdf(
    file: UploadFile = File(...),
    cutoff_score: float = Query(default=65.0, ge=0.0, le=100.0),
):
    """Upload a JD PDF/DOCX and automatically extract job details and required skills."""
    try:
        content = await file.read()
        service = get_recruiter_service()
        job = service.create_job_from_file(
            file_bytes=content,
            filename=file.filename or "job_description.pdf",
            cutoff_score=cutoff_score,
        )
        return {"success": True, "job": job}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        logger.exception("JD PDF upload failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/jobs")
def list_jobs():
    service = get_recruiter_service()
    jobs = service.db.list_jobs(include_vectors=False)
    return {"success": True, "jobs": jobs}


@router.delete("/jobs/{job_id}")
def delete_job(job_id: int):
    service = get_recruiter_service()
    deleted = service.db.delete_job(job_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Job Description #{job_id} not found.")
    return {"success": True, "deleted_id": job_id}


# ------------------------------------------------------------------
# Screening, Matching, Dashboard & History
# ------------------------------------------------------------------


@router.post("/jobs/{job_id}/screen")
def screen_job(job_id: int, request: Optional[ScreenJobRequest] = None):
    """Run resume-to-job matching and rank candidates for the specified job opening."""
    try:
        service = get_recruiter_service()
        req = request or ScreenJobRequest()
        result = service.screen_job(
            job_id=job_id,
            candidate_ids=req.candidate_ids,
            cutoff_score=req.cutoff_score,
        )
        return {"success": True, **result}
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))
    except Exception as error:
        logger.exception("Screening failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/dashboard")
def get_dashboard(
    job_id: Optional[int] = Query(default=None),
    run_id: Optional[int] = Query(default=None),
):
    """Return shortlisted, rejected, and ranked candidates for a job or screening run."""
    try:
        service = get_recruiter_service()
        result = service.get_dashboard(job_id=job_id, run_id=run_id)
        return {"success": True, **result}
    except Exception as error:
        logger.exception("Dashboard fetch failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.patch("/applications/{application_id}/status")
def update_application_status(application_id: int, request: StatusUpdateRequest):
    """Manually override a candidate's shortlist/rejected status."""
    try:
        service = get_recruiter_service()
        updated = service.update_application_status(application_id, request.status)
        return {"success": True, "application": updated}
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        logger.exception("Status update failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/applications/{application_id}/ai-review")
def generate_ai_review(application_id: int):
    """Generate and persist an optional AI recruiter evaluation brief for an application."""
    try:
        service = get_recruiter_service()
        updated = service.generate_ai_review(application_id)
        return {"success": True, "application": updated}
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error))
    except Exception as error:
        logger.exception("AI review failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/history")
def get_application_history(
    job_id: Optional[int] = Query(default=None),
    candidate_id: Optional[int] = Query(default=None),
    status: Optional[str] = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
):
    """Retrieve historical screening runs and job application matching results."""
    try:
        service = get_recruiter_service()
        result = service.get_history(
            job_id=job_id,
            candidate_id=candidate_id,
            status=status,
            limit=limit,
        )
        return {"success": True, **result}
    except Exception as error:
        logger.exception("History retrieval failed")
        raise HTTPException(status_code=500, detail=str(error))


@router.get("/report/download/{fmt}")
def download_project_report(fmt: str):
    """Direct browser download endpoint for the project report in pdf, html, or docx format."""
    fmt_lower = fmt.lower()
    mapping = {
        "pdf": (DEFAULT_PDF_PATH, "application/pdf", "3PigeonAI_Anna_University_Project_Report.pdf"),
        "html": (DEFAULT_HTML_PATH, "text/html", "3PigeonAI_Project_Report_Interactive.html"),
        "docx": (
            DEFAULT_DOCX_PATH,
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "3PigeonAI_Anna_University_Project_Report.docx",
        ),
    }
    if fmt_lower not in mapping:
        raise HTTPException(status_code=400, detail="Unsupported format. Choose pdf, html, or docx.")

    target_path, media_type, download_name = mapping[fmt_lower]
    if not target_path.exists():
        generate_project_report()
    return FileResponse(path=str(target_path), media_type=media_type, filename=download_name)
