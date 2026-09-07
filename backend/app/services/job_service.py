"""Job service."""
import uuid
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.jobs import JobCreate, JobResponse, JobListResponse
from app.services.candidate_store import store


class JobService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db

    async def create_job(self, payload: JobCreate) -> JobResponse:
        data = payload.model_dump()
        created = store.create_job_posting(data)
        return JobResponse.model_validate(created)

    async def list_jobs(self) -> JobListResponse:
        items = store.list_job_postings()
        job_responses = [JobResponse.model_validate(j) for j in items]
        return JobListResponse(items=job_responses, total=len(job_responses))

    async def get_job(self, job_id: uuid.UUID) -> Optional[JobResponse]:
        j = store.get_job_posting(job_id)
        if not j:
            return None
        return JobResponse.model_validate(j)

    async def delete_job(self, job_id: uuid.UUID) -> None:
        store.delete_job_posting(job_id)