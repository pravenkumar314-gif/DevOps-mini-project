from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.services.jd_service import JDService

router = APIRouter(
    prefix="/jd",
    tags=["Job Description"]
)


@router.post("/upload")
def upload_job_description(
    file: UploadFile = File(...)
):

    try:
        return JDService.process_document(file)

    except Exception as e:

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
