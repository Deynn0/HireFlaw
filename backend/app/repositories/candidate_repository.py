"""Candidate repository — CRUD operations."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.candidate import Candidate

class CandidateRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get(self, candidate_id: uuid.UUID):
        return await self.db.get(Candidate, candidate_id)

    async def create(self, **kwargs) -> Candidate:
        obj = Candidate(**kwargs)
        self.db.add(obj)
        await self.db.flush()
        return obj

    async def delete(self, candidate_id: uuid.UUID) -> None:
        obj = await self.get(candidate_id)
        if obj:
            await self.db.delete(obj)