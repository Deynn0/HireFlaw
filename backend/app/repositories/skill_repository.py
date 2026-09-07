"""Skill repository."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.skill import Skill

class SkillRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_all(self):
        result = await self.db.execute(select(Skill))
        return result.scalars().all()