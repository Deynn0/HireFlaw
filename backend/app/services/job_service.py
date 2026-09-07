"""Job service."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.jobs import JobCreate, JobResponse, JobListResponse

class JobService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_job(self, payload: JobCreate) -> JobResponse:
        return JobResponse(id=uuid.uuid4(), **payload.model_dump())

    async def list_jobs(self) -> JobListResponse:
        return JobListResponse(items=[], total=0)

    async def get_job(self, job_id: uuid.UUID):
        return None

    async def delete_job(self, job_id: uuid.UUID) -> None:
        pass