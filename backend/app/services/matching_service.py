"""Matching service."""
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.matching import MatchRequest, MatchResponse, RankRequest, RankResponse

class MatchingService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def match(self, request: MatchRequest) -> MatchResponse:
        # TODO: load candidate + job, invoke MatchingAgent
        return MatchResponse(
            candidate_id=request.candidate_id, job_id=request.job_id,
            overall_score=0.0, skill_score=0.0, experience_score=0.0,
            education_score=0.0, semantic_score=0.0, gap_analysis={}
        )

    async def rank(self, request: RankRequest) -> RankResponse:
        return RankResponse(job_id=request.job_id, rankings=[])