"""Resume service — orchestrates file storage and Celery task dispatch."""
import uuid
from typing import Optional
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

class ResumeService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def enqueue_parse(self, file: UploadFile, webhook_url=None, priority=5):
        from app.schemas.resume import ParseJobResponse
        job_id = uuid.uuid4()
        # TODO: save file to disk, create ProcessingJob record, dispatch Celery task
        return ParseJobResponse(job_id=job_id, status="queued", estimated_seconds=15)

    async def get_job_status(self, job_id: uuid.UUID):
        from app.schemas.resume import ParseJobResponse
        # TODO: query ProcessingJob from DB
        return ParseJobResponse(job_id=job_id, status="processing")

    async def enqueue_batch(self, files, webhook_url=None):
        from app.schemas.resume import BatchJobResponse
        batch_id = uuid.uuid4()
        return BatchJobResponse(batch_id=batch_id, file_count=len(files), status="queued")

    async def get_batch_status(self, batch_id: uuid.UUID):
        from app.schemas.resume import BatchJobResponse
        return BatchJobResponse(batch_id=batch_id, file_count=0, status="processing")