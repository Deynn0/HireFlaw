"""Skills taxonomy API endpoints."""

import uuid
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.skill import SkillResponse, SkillListResponse
from app.services.skill_service import SkillService

router = APIRouter()


@router.get("", response_model=SkillListResponse)
async def list_skills(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    category: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> SkillListResponse:
    """List taxonomy skill nodes."""
    service = SkillService(db)
    return await service.list_skills(page=page, page_size=page_size, category=category, search=search)


@router.get("/{skill_id}", response_model=SkillResponse)
async def get_skill(
    skill_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> SkillResponse:
    """Get a single skill node with aliases and hierarchy."""
    service = SkillService(db)
    return await service.get_skill(skill_id)
