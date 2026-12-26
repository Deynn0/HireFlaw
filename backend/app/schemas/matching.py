"""Pydantic schemas — Matching."""

import uuid
from typing import Any

from pydantic import BaseModel


class MatchWeights(BaseModel):
    skills: float = 0.50
    experience: float = 0.25
    education: float = 0.10
    semantic: float = 0.15


class MatchRequest(BaseModel):
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    weights: MatchWeights | None = None


class GapItem(BaseModel):
    skill_id: str
    canonical_name: str | None = None
    resources: list[dict[str, str]] | None = None


class MatchResponse(BaseModel):
    candidate_id: uuid.UUID
    job_id: uuid.UUID
    overall_score: float
    skill_score: float
    experience_score: float
    education_score: float
    semantic_score: float
    gap_analysis: dict[str, Any]


class RankRequest(BaseModel):
    job_id: uuid.UUID
    candidate_ids: list[uuid.UUID] | None = None  # None = rank all
    weights: MatchWeights | None = None
    top_k: int = 20


class RankedCandidate(BaseModel):
    candidate_id: uuid.UUID
    rank: int
    overall_score: float


class RankResponse(BaseModel):
    job_id: uuid.UUID
    rankings: list[RankedCandidate]
