"""Resume repository."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.resume import Resume

class ResumeRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, **kwargs) -> Resume:
        obj = Resume(**kwargs)
        self.db.add(obj)
        await self.db.flush()
        return obj