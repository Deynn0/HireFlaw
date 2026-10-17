import hashlib
import uuid
from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, get_db_optional, verify_api_key
from app.schemas.jobs import JobCreate, JobListResponse, JobResponse
from app.services.job_service import JobService

router = APIRouter()


@router.post("", response_model=JobResponse, status_code=201)
async def create_job(
    payload: JobCreate,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> JobResponse:
    """Create a new job description."""
    service = JobService(db)
    return await service.create_job(payload)


@router.get("", response_model=JobListResponse)
async def list_jobs(
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> JobListResponse:
    """List all job descriptions."""
    service = JobService(db)
    return await service.list_jobs()


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: uuid.UUID,
    request: Request,
    response: Response,
    db: Optional[AsyncSession] = Depends(get_db_optional),
    _: str = Depends(verify_api_key),
) -> Any:
    """Get a single job description with ETag caching and graceful fallback."""
    service = JobService(db)
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")

    etag_raw = f"{job.id}:{job.title}:{job.company}:{job.min_experience_years}"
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


@router.delete("/{job_id}", status_code=204)
async def delete_job(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> None:
    """Delete a job description."""
    service = JobService(db)
    await service.delete_job(job_id)
