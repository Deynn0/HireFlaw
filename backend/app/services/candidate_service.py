"""Candidate service."""
import uuid
from typing import Any

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.candidate import CandidateListResponse, CandidateResponse
from app.services.candidate_store import store


class CandidateService:
    def __init__(self, db: AsyncSession | None = None) -> None:
        self.db = db

    async def list_candidates(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        skills: list[str] | None = None,
    ) -> CandidateListResponse:
        data = store.list_candidates(page=page, page_size=page_size, search=search, skills=skills)
        items = [CandidateResponse.model_validate(c) for c in data["items"]]
        return CandidateListResponse(
            items=items,
            total=data["total"],
            page=data["page"],
            page_size=data["page_size"],
        )

    async def get_candidate(self, candidate_id: uuid.UUID) -> CandidateResponse | None:
        c = store.get_candidate(candidate_id)
        if not c:
            return None
        return CandidateResponse.model_validate(c)

    async def create_candidate(self, candidate_data: dict[str, Any]) -> CandidateResponse:
        created = store.add_candidate(candidate_data)
        return CandidateResponse.model_validate(created)

    async def delete_candidate(self, candidate_id: uuid.UUID) -> None:
        store.delete_candidate(candidate_id)