"""Resume parsing endpoints."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.resume import ParseJobResponse
from app.services.resume_service import ResumeService

router = APIRouter()


@router.post("", response_model=ParseJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_resume(
    file: UploadFile = File(..., description="PDF, DOCX, or TXT resume file"),
    webhook_url: Optional[str] = Form(None),
    priority: int = Form(5, ge=1, le=10),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> ParseJobResponse:
    """Upload a resume for async parsing."""
    service = ResumeService(db)
    job = await service.enqueue_parse(file, webhook_url=webhook_url, priority=priority)
    return job


@router.get("/{job_id}", response_model=ParseJobResponse)
async def get_parse_status(
    job_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> ParseJobResponse:
    """Poll the status of a parsing job."""
    service = ResumeService(db)
    job = await service.get_job_status(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return job
