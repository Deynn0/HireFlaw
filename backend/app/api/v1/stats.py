"""Dashboard stats endpoint."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_optional, verify_api_key
from app.models.candidate import Candidate
from app.models.match import Match
from app.models.resume import Resume
from app.services.candidate_store import store

router = APIRouter()


class StatsResponse(BaseModel):
    candidates: int
    resumes_parsed: int
    jobs: int
    matches: int


@router.get("", response_model=StatsResponse)
async def get_stats(
    db: AsyncSession = Depends(get_db_optional),
    _: str = Depends(verify_api_key),
) -> StatsResponse:
    """Return aggregate counts for the dashboard."""
    # Job postings live in the in-memory store (always available)
    jobs_count = len(store.list_job_postings())

    # If the database session is unavailable (e.g. DB not reachable), return
    # zeros rather than crashing with an AttributeError → 500.
    if db is None:
        return StatsResponse(
            candidates=0,
            resumes_parsed=0,
            jobs=jobs_count,
            matches=0,
        )

    # Query real counts from the database
    candidates_count = await db.scalar(select(func.count()).select_from(Candidate))
    resumes_parsed_count = await db.scalar(select(func.count()).select_from(Resume))
    matches_count = await db.scalar(select(func.count()).select_from(Match))

    return StatsResponse(
        candidates=candidates_count or 0,
        resumes_parsed=resumes_parsed_count or 0,
        jobs=jobs_count,
        matches=matches_count or 0,
    )
