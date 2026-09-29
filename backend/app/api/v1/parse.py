"""Resume parsing endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.resume import ParseJobResponse
from app.services.resume_service import ResumeService
from app.services.candidate_store import store

router = APIRouter()


@router.get("", response_model=List[ParseJobResponse])
async def list_parse_jobs(
    db: Optional[AsyncSession] = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> List[ParseJobResponse]:
    """List recent resume parsing jobs."""
    jobs = list(store._jobs.values())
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
):
    """Delete or cancel a parsing job from history."""
    key = str(job_id)
    if key in store._jobs:
        del store._jobs[key]
        store._save()
    return None



@router.post("", response_model=ParseJobResponse, status_code=status.HTTP_202_ACCEPTED)
async def upload_resume(
    file: UploadFile = File(..., description="PDF, DOCX, or TXT resume file"),
    webhook_url: Optional[str] = Form(None),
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
