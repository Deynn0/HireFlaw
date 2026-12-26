"""Taxonomy repository."""
from sqlalchemy.ext.asyncio import AsyncSession


class TaxonomyRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db