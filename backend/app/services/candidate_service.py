"""Candidate service."""
import uuid
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession

class CandidateService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_candidates(self, page=1, page_size=20, search=None, skills=None):
        from app.schemas.candidate import CandidateListResponse
        return CandidateListResponse(items=[], total=0, page=page, page_size=page_size)

    async def get_candidate(self, candidate_id: uuid.UUID):
        return None  # TODO: query DB

    async def delete_candidate(self, candidate_id: uuid.UUID) -> None:
        pass  # TODO: delete from DB