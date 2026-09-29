"""Skill service — taxonomy queries with database support and rich taxonomy fallback."""

from typing import Optional
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skill import Skill
from app.schemas.skill import SkillResponse, SkillListResponse
from app.services.taxonomy_service import TaxonomyService


class SkillService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db

    async def list_skills(
        self,
        page: int = 1,
        page_size: int = 50,
        category: Optional[str] = None,
        domain: Optional[str] = None,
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

        # Fallback to rich TaxonomyService catalog
        data = TaxonomyService.get_skills(
            search=search,
            domain=domain,
            category=category,
            page=page,
            page_size=page_size,
        )

        responses = [
            SkillResponse(
                id=s.get("id"),
                name=s.get("name"),
                taxonomy_id=s.get("taxonomy_id", ""),
                category=s.get("category", "General"),
                domain=s.get("domain", ""),
                description=s.get("description", ""),
                aliases=s.get("aliases", []),
            )
            for s in data["items"]
        ]
        return SkillListResponse(
            items=responses,
            total=data["total"],
            page=data["page"],
            page_size=data["page_size"],
        )

    async def get_skill(self, skill_id: uuid.UUID | str) -> Optional[SkillResponse]:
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

        # Fallback to TaxonomyService
        node = TaxonomyService.get_skill_by_id(skill_id)
        if node:
            return SkillResponse(
                id=node.get("id"),
                name=node.get("name"),
                taxonomy_id=node.get("taxonomy_id", ""),
                category=node.get("category", "General"),
                domain=node.get("domain", ""),
                description=node.get("description", ""),
                aliases=node.get("aliases", []),
            )
        return None