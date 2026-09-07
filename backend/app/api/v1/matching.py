"""Matching API endpoints."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.matching import MatchRequest, MatchResponse, RankRequest, RankResponse
from app.services.matching_service import MatchingService

router = APIRouter()


@router.post("/match", response_model=MatchResponse)
async def match_candidate_to_job(
    request: MatchRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> MatchResponse:
    """Score a single candidate against a job description."""
    service = MatchingService(db)
    return await service.match(request)


@router.post("/rank", response_model=RankResponse)
async def rank_candidates_for_job(
    request: RankRequest,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> RankResponse:
    """Rank multiple candidates for a given job."""
    service = MatchingService(db)
    return await service.rank(request)
