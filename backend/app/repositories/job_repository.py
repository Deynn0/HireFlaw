"""Job repository."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.job import Job


class JobRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, job_id: uuid.UUID) -> Job | None:
        return await self.db.get(Job, job_id)