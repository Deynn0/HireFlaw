"""Batch resume upload endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.resume import BatchJobResponse
from app.services.resume_service import ResumeService

router = APIRouter()


@router.post("", response_model=BatchJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_batch(
    files: List[UploadFile] = File(...),
    webhook_url: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> BatchJobResponse:
    """Submit a batch of resumes for processing."""
    service = ResumeService(db)
    batch = await service.enqueue_batch(files, webhook_url=webhook_url)
    return batch


@router.get("/{batch_id}", response_model=BatchJobResponse)
async def get_batch_status(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> BatchJobResponse:
    """Get progress of a batch job."""
    service = ResumeService(db)
    return await service.get_batch_status(batch_id)
