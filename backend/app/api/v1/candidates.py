"""Candidates API endpoints."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.candidate import CandidateResponse, CandidateListResponse
from app.services.candidate_service import CandidateService

router = APIRouter()


@router.get("", response_model=CandidateListResponse)
async def list_candidates(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None),
    skills: Optional[List[str]] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> CandidateListResponse:
    """List all parsed candidates with optional filtering."""
    service = CandidateService(db)
    return await service.list_candidates(page=page, page_size=page_size, search=search, skills=skills)


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> CandidateResponse:
    """Get full candidate profile."""
    service = CandidateService(db)
    candidate = await service.get_candidate(candidate_id)
    if not candidate:
        raise HTTPException(status_code=404, detail="Candidate not found.")
    return candidate


@router.delete("/{candidate_id}", status_code=204)
async def delete_candidate(
    candidate_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> None:
    """Delete a candidate and all associated data."""
    service = CandidateService(db)
    await service.delete_candidate(candidate_id)
