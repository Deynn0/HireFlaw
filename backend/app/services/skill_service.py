"""Skill service — taxonomy queries with database support and catalog fallback."""

from typing import Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skill import Skill
from app.schemas.skill import SkillResponse, SkillListResponse

SKILL_CATALOG = [
    {"id": "a1111111-1111-1111-1111-111111111111", "name": "Python", "category": "Programming Languages", "taxonomy_id": "esco:S0001", "aliases": ["python3", "py"]},
    {"id": "a2222222-2222-2222-2222-222222222222", "name": "JavaScript", "category": "Programming Languages", "taxonomy_id": "esco:S0002", "aliases": ["js", "ecmascript"]},
    {"id": "a3333333-3333-3333-3333-333333333333", "name": "TypeScript", "category": "Programming Languages", "taxonomy_id": "esco:S0003", "aliases": ["ts"]},
    {"id": "a4444444-4444-4444-4444-444444444444", "name": "React", "category": "Frontend Frameworks", "taxonomy_id": "esco:S0012", "aliases": ["reactjs", "react.js"]},
    {"id": "a5555555-5555-5555-5555-555555555555", "name": "FastAPI", "category": "Web Frameworks", "taxonomy_id": "esco:S0010", "aliases": ["fast api"]},
    {"id": "a6666666-6666-6666-6666-666666666666", "name": "PostgreSQL", "category": "Databases", "taxonomy_id": "esco:S0020", "aliases": ["postgres", "pg"]},
    {"id": "a7777777-7777-7777-7777-777777777777", "name": "Docker", "category": "DevOps", "taxonomy_id": "esco:S0030", "aliases": ["containerization"]},
    {"id": "a8888888-8888-8888-8888-888888888888", "name": "Git", "category": "Tools", "taxonomy_id": "esco:S0050", "aliases": ["github", "gitlab"]},
    {"id": "a9999999-9999-9999-9999-999999999999", "name": "REST APIs", "category": "Web Frameworks", "taxonomy_id": "esco:S0009", "aliases": ["restful"]},
    {"id": "b1111111-1111-1111-1111-111111111111", "name": "Tailwind CSS", "category": "Frontend Frameworks", "taxonomy_id": "esco:S0015", "aliases": ["tailwind"]},
]


class SkillService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db

    async def list_skills(
        self,
        page: int = 1,
        page_size: int = 50,
        category: Optional[str] = None,
        search: Optional[str] = None,
    ) -> SkillListResponse:
        # Try database first if available
        if self.db is not None:
            try:
                stmt = select(Skill)
                if category:
                    stmt = stmt.where(Skill.category.ilike(f"%{category}%"))
                if search:
                    stmt = stmt.where(Skill.name.ilike(f"%{search}%"))

                result = await self.db.execute(stmt)
                db_skills = result.scalars().all()
                if db_skills:
                    total = len(db_skills)
                    start = (page - 1) * page_size
                    paged = db_skills[start : start + page_size]
                    responses = [
                        SkillResponse(
                            id=s.id,
                            name=s.name,
                            category=s.category or "General",
                            taxonomy_id=s.taxonomy_id or "",
                            aliases=s.aliases or [],
                        )
                        for s in paged
                    ]
                    return SkillListResponse(items=responses, total=total, page=page, page_size=page_size)
            except Exception:
                pass

        # Fallback to catalog
        items = SKILL_CATALOG
        if category:
            items = [s for s in items if s.get("category", "").lower() == category.lower()]
        if search:
            q = search.lower()
            items = [s for s in items if q in s["name"].lower() or any(q in a.lower() for a in s.get("aliases", []))]

        responses = [SkillResponse.model_validate(s) for s in items]
        return SkillListResponse(items=responses, total=len(responses), page=page, page_size=page_size)

    async def get_skill(self, skill_id: uuid.UUID) -> Optional[SkillResponse]:
        if self.db is not None:
            try:
                result = await self.db.execute(select(Skill).where(Skill.id == skill_id))
                s = result.scalar_one_or_none()
                if s:
                    return SkillResponse(
                        id=s.id,
                        name=s.name,
                        category=s.category or "General",
                        taxonomy_id=s.taxonomy_id or "",
                        aliases=s.aliases or [],
                    )
            except Exception:
                pass

        sid = str(skill_id)
        for s in SKILL_CATALOG:
            if s["id"] == sid:
                return SkillResponse.model_validate(s)
        return None