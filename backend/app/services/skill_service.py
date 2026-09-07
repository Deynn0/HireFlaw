"""Skill service."""
from typing import Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.skill import SkillResponse, SkillListResponse

SKILL_CATALOG = [
    {"id": "a1111111-1111-1111-1111-111111111111", "name": "Python", "category": "Backend", "taxonomy_id": "ESCO-001", "aliases": ["python3", "py"]},
    {"id": "a2222222-2222-2222-2222-222222222222", "name": "JavaScript", "category": "Frontend", "taxonomy_id": "ESCO-002", "aliases": ["js", "ecmascript"]},
    {"id": "a3333333-3333-3333-3333-333333333333", "name": "TypeScript", "category": "Frontend", "taxonomy_id": "ESCO-003", "aliases": ["ts"]},
    {"id": "a4444444-4444-4444-4444-444444444444", "name": "React", "category": "Frontend", "taxonomy_id": "ESCO-004", "aliases": ["reactjs", "react.js"]},
    {"id": "a5555555-5555-5555-5555-555555555555", "name": "FastAPI", "category": "Backend", "taxonomy_id": "ESCO-005", "aliases": ["fast-api"]},
    {"id": "a6666666-6666-6666-6666-666666666666", "name": "PostgreSQL", "category": "Database", "taxonomy_id": "ESCO-006", "aliases": ["postgres", "pg"]},
    {"id": "a7777777-7777-7777-7777-777777777777", "name": "Docker", "category": "DevOps", "taxonomy_id": "ESCO-007", "aliases": ["containerization"]},
    {"id": "a8888888-8888-8888-8888-888888888888", "name": "Git", "category": "DevOps", "taxonomy_id": "ESCO-008", "aliases": ["github", "gitlab"]},
    {"id": "a9999999-9999-9999-9999-999999999999", "name": "REST APIs", "category": "Backend", "taxonomy_id": "ESCO-009", "aliases": ["restful"]},
    {"id": "b1111111-1111-1111-1111-111111111111", "name": "Tailwind CSS", "category": "Frontend", "taxonomy_id": "ESCO-010", "aliases": ["tailwind"]},
]


class SkillService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db

    async def list_skills(self, page: int = 1, page_size: int = 50, category: Optional[str] = None, search: Optional[str] = None) -> SkillListResponse:
        items = SKILL_CATALOG
        if category:
            items = [s for s in items if s.get("category", "").lower() == category.lower()]
        if search:
            q = search.lower()
            items = [s for s in items if q in s["name"].lower() or any(q in a.lower() for a in s.get("aliases", []))]

        responses = [SkillResponse.model_validate(s) for s in items]
        return SkillListResponse(items=responses, total=len(responses), page=page, page_size=page_size)

    async def get_skill(self, skill_id: uuid.UUID) -> Optional[SkillResponse]:
        sid = str(skill_id)
        for s in SKILL_CATALOG:
            if s["id"] == sid:
                return SkillResponse.model_validate(s)
        return None