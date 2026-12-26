"""Match repository."""
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.match import Match


class MatchRepository:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, **kwargs: Any) -> Match:
        obj = Match(**kwargs)
        self.db.add(obj)
        await self.db.flush()
        return obj