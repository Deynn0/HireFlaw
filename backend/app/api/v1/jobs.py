"""Jobs API endpoints."""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.jobs import JobCreate, JobResponse, JobListResponse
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
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> JobResponse:
    """Get a single job description."""
    service = JobService(db)
    job = await service.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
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
