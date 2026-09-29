"""Skills taxonomy API endpoints — search, hierarchical tree, normalization tester, and emerging radar."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db, verify_api_key
from app.schemas.skill import (
    ApproveEmergingRequest,
    EmergingSkillResponse,
    HierarchyTreeResponse,
    SkillListResponse,
    SkillMatchRequest,
    SkillMatchResponse,
    SkillResponse,
    TaxonomyStatsResponse,
)
from app.services.skill_service import SkillService
from app.services.taxonomy_service import TaxonomyService

router = APIRouter()


@router.get("", response_model=SkillListResponse)
async def list_skills(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    category: Optional[str] = Query(None),
    domain: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> SkillListResponse:
    """List taxonomy skill nodes with filtering by domain, category, and search."""
    service = SkillService(db)
    return await service.list_skills(
        page=page,
        page_size=page_size,
        category=category,
        domain=domain,
        search=search,
    )


@router.get("/hierarchy", response_model=HierarchyTreeResponse)
async def get_taxonomy_hierarchy(
    _: str = Depends(verify_api_key),
) -> HierarchyTreeResponse:
    """Return the complete 3-level taxonomy hierarchy: Domain -> Subdomain -> Skills."""
    tree = TaxonomyService.get_hierarchy_tree()
    return HierarchyTreeResponse(**tree)


@router.get("/stats", response_model=TaxonomyStatsResponse)
async def get_taxonomy_stats(
    _: str = Depends(verify_api_key),
) -> TaxonomyStatsResponse:
    """Return taxonomy high-level statistics and ESCO coverage."""
    stats = TaxonomyService.get_stats()
    return TaxonomyStatsResponse(**stats)


@router.post("/match", response_model=SkillMatchResponse)
async def match_raw_skill(
    request: SkillMatchRequest,
    _: str = Depends(verify_api_key),
) -> SkillMatchResponse:
    """Live AI & rule-based skill normalization tester.

    Executes: Exact Canonical Match -> Alias Dictionary Lookup -> RapidFuzz Token Sort Ratio.
    """
    result = TaxonomyService.match_skill(request.raw_skill)
    skill_data = result.get("skill")
    skill_resp = SkillResponse(**skill_data) if skill_data else None

    return SkillMatchResponse(
        raw=result["raw"],
        matched=result["matched"],
        confidence=result["confidence"],
        strategy=result["strategy"],
        canonical_name=result.get("canonical_name"),
        matched_term=result.get("matched_term"),
        skill=skill_resp,
    )


@router.get("/emerging", response_model=List[EmergingSkillResponse])
async def list_emerging_skills(
    _: str = Depends(verify_api_key),
) -> List[EmergingSkillResponse]:
    """Retrieve staging queue of emerging/unrecognized skills detected during parsing."""
    items = TaxonomyService.get_emerging_skills()
    return [EmergingSkillResponse(**item) for item in items]


@router.post("/emerging/approve", response_model=SkillResponse)
async def approve_emerging_skill(
    request: ApproveEmergingRequest,
    _: str = Depends(verify_api_key),
) -> SkillResponse:
    """Approve an emerging skill and add it into the canonical taxonomy."""
    node = TaxonomyService.approve_emerging_skill(
        name=request.name,
        domain=request.domain or "Software Engineering",
        category=request.category or "Emerging Tech",
        aliases=request.aliases,
    )
    return SkillResponse(**node)


@router.get("/{skill_id}", response_model=SkillResponse)
async def get_skill(
    skill_id: str,
    db: AsyncSession = Depends(get_db),
    _: str = Depends(verify_api_key),
) -> SkillResponse:
    """Get a single skill node with metadata, taxonomy ID, and synonyms."""
    service = SkillService(db)
    skill = await service.get_skill(skill_id)
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found in taxonomy")
    return skill
