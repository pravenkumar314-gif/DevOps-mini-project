"""
Document Upload API

Uploads and processes Resume or
Job Description documents.
"""

from fastapi import APIRouter
from fastapi import File
from fastapi import HTTPException
from fastapi import Query
from fastapi import UploadFile

from backend.core.document_type import DocumentType
from backend.services.document_service import DocumentService
from backend.utils.logger import logger


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    summary="Upload Resume or Job Description",
    description="""
Upload a Resume or Job Description.

Examples

POST /documents/upload?type=resume

POST /documents/upload?type=jd
"""
)
async def upload_document(
    file: UploadFile = File(...),
    type: str = Query(...)
):
    """
    Generic upload endpoint.
    """

    try:

        document_type = type.lower()

        # ----------------------------------------
        # Validate document type
        # ----------------------------------------

        if document_type not in DocumentType.SUPPORTED:

            raise HTTPException(
                status_code=400,
                detail=(
                    f"Unsupported document type: "
                    f"{document_type}"
                )
            )

        logger.info(
            "Uploading %s : %s",
            document_type,
            file.filename
        )

        # ----------------------------------------
        # Process document
        # ----------------------------------------

        result = DocumentService.process_document(
            file=file,
            document_type=document_type
        )

        logger.info(
            "%s uploaded successfully.",
            file.filename
        )

        # ----------------------------------------
        # Response
        # ----------------------------------------

        return {

            "success": True,

            "document_type": document_type,

            "filename": result["filename"],

            "characters": result["characters"],

            "chunks": result["total_chunks"],

            "processed_file": result["processed_file"],

            "chunk_file": result["chunk_file"],

            "embedding_file": result["embedding_file"],

            "vectors_in_database":
                result["vectors_in_database"]

        }

    except HTTPException:

        raise

    except Exception as error:

        logger.exception(error)

        raise HTTPException(

            status_code=500,

            detail=str(error)

        )