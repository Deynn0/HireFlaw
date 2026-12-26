import hashlib
import uuid
from typing import Any

import structlog
from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    Request,
    Response,
    UploadFile,
    status,
)
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_db_optional, verify_api_key
from app.api.v1.auth import UserResponse, get_authenticated_user
from app.schemas.resume import ParseJobResponse
from app.services.candidate_store import StoreError, store
from app.services.resume_service import ResumeService

logger = structlog.get_logger(__name__)

router = APIRouter()


@router.get("", response_model=list[ParseJobResponse])
async def list_parse_jobs(
    db: AsyncSession | None = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> list[ParseJobResponse]:
    """List recent resume parsing jobs."""
    jobs = store.list_jobs()
    res = []
    for j in reversed(jobs):
        cid = None
        cand_name = j.get("candidate_name")
        if j.get("candidate_id"):
            try:
                cid = uuid.UUID(str(j["candidate_id"]))
                if not cand_name:
                    cand = store.get_candidate(str(cid))
                    if cand:
                        cand_name = cand.get("name")
            except Exception:
                cid = None
        
        parsed_data = j.get("parsed_data")
        if not cand_name and isinstance(parsed_data, dict):
            cand_name = parsed_data.get("name")

        try:
            jid = uuid.UUID(str(j["job_id"]))
        except Exception:
            jid = uuid.uuid4()

        validation = j.get("validation") or (parsed_data.get("validation") if isinstance(parsed_data, dict) else None)

        res.append(ParseJobResponse(
            job_id=jid,
            status=j.get("status", "queued"),
            candidate_id=cid,
            candidate_name=cand_name,
            filename=j.get("filename"),
            file_type=j.get("file_type"),
            created_at=j.get("created_at"),
            processing_time_ms=j.get("processing_time_ms"),
            estimated_seconds=j.get("estimated_seconds"),
            error=j.get("error"),
            parsed_data=parsed_data,
            validation=validation,
        ))
    return res


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_parse_job(
    job_id: uuid.UUID,
    _: str = Depends(verify_api_key),
) -> None:
    """Delete or cancel a parsing job from history."""
    store.delete_job(job_id)
    return None


@router.patch("/{job_id}", response_model=ParseJobResponse)
async def update_parse_job(
    job_id: uuid.UUID,
    payload: dict[str, Any],
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> ParseJobResponse:
    """Update mutable fields of a parse job."""
    store.update_job(job_id, payload)
    service = ResumeService(db)
    job = await service.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job




@router.post("", response_model=ParseJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_resume(
    file: UploadFile = File(..., description="PDF, DOCX, or TXT resume file"),
    webhook_url: str | None = Form(None),
    priority: int = Form(5, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> ParseJobResponse:
    """Upload a resume for async parsing."""
    from app.security.validation import validate_resume_file
    await validate_resume_file(file)
    await file.seek(0)
    service = ResumeService(db)
    job = await service.enqueue_parse(file, webhook_url=webhook_url, priority=priority)
    return job


@router.get("/{job_id}", response_model=ParseJobResponse)
@router.get("/status/{job_id}", response_model=ParseJobResponse, include_in_schema=False)
@router.get("/jobs/{job_id}", response_model=ParseJobResponse, include_in_schema=False)
async def get_parse_status(
    job_id: uuid.UUID,
    request: Request,
    response: Response,
    db: AsyncSession | None = Depends(get_db_optional),
    _: str = Depends(verify_api_key),
    auth_user: UserResponse | None = Depends(get_authenticated_user),
) -> Any:
    """Poll the status and extracted data of a resume parsing job.

    Handles edge cases:
    - UUID path validation (FastAPI 422 for malformed UUIDs)
    - 404 Not Found for non-existent jobs
    - Authorization check for owner-scoped jobs (403 Forbidden)
    - Storage and unexpected error recovery (503 / 500)
    - Frequent polling performance optimization via HTTP ETag / 304 Not Modified
    - Non-blocking database session handling with store fallback
    """
    service = ResumeService(db)
    user_id = auth_user.id if auth_user else None
    is_admin = (auth_user.role.lower() == "admin") if auth_user and auth_user.role else False

    try:
        job = await service.get_job_status(
            job_id,
            request_user_id=user_id,
            is_admin=is_admin,
        )
    except HTTPException:
        raise
    except StoreError as exc:
        logger.error("storage_error_during_get_job", job_id=str(job_id), error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Storage service temporarily unavailable. Please retry shortly.",
        ) from exc
    except Exception as exc:
        logger.error("unexpected_error_during_get_job", job_id=str(job_id), error=str(exc), exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while retrieving job status.",
        ) from exc

    if not job:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job not found.")

    # High-performance frequent polling: compute ETag from state properties
    etag_raw = f"{job.job_id}:{job.status}:{job.processing_time_ms}:{job.created_at}"
    etag = f'"{hashlib.md5(etag_raw.encode()).hexdigest()}"'

    if_none_match = request.headers.get("if-none-match")
    if if_none_match and if_none_match.strip() == etag:
        return Response(
            status_code=status.HTTP_304_NOT_MODIFIED,
            headers={"ETag": etag, "Cache-Control": "no-cache, must-revalidate"},
        )

    response.headers["ETag"] = etag
    response.headers["Cache-Control"] = "no-cache, must-revalidate"
    return job


get_job = get_parse_status

