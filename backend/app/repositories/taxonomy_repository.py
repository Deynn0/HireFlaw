"""Taxonomy repository."""
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.skill_taxonomy import SkillTaxonomy

class TaxonomyRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db