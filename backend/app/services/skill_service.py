"""Skill service."""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession

class SkillService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_skills(self, page=1, page_size=50, category=None, search=None):
        from app.schemas.skill import SkillListResponse
        return SkillListResponse(items=[], total=0, page=page, page_size=page_size)

    async def get_skill(self, skill_id: uuid.UUID):
        return None