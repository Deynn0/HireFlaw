"""Pydantic schemas — Skill and Taxonomy."""

from __future__ import annotations

import uuid
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class SkillResponse(BaseModel):
    id: uuid.UUID | str
    name: str
    taxonomy_id: Optional[str] = None
    category: Optional[str] = None
    domain: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[uuid.UUID | str] = None
    aliases: Optional[List[str]] = None

    model_config = {"from_attributes": True}


class SkillListResponse(BaseModel):
    items: List[SkillResponse]
    total: int
    page: int
    page_size: int


class SkillMatchRequest(BaseModel):
    raw_skill: str


class SkillMatchResponse(BaseModel):
    raw: str
    matched: bool
    confidence: float
    strategy: str
    canonical_name: Optional[str] = None
    matched_term: Optional[str] = None
    skill: Optional[SkillResponse] = None


class SubdomainHierarchyNode(BaseModel):
    subdomain: str
    count: int
    skills: List[SkillResponse]


class DomainHierarchyNode(BaseModel):
    domain: str
    count: int
    subdomains: List[SubdomainHierarchyNode]


class HierarchyTreeResponse(BaseModel):
    domains: List[DomainHierarchyNode]
    total_skills: int
    total_domains: int


class TaxonomyStatsResponse(BaseModel):
    total_skills: int
    total_domains: int
    total_categories: int
    total_aliases: int
    esco_mapped_count: int
    esco_coverage_pct: float
    emerging_pending_count: int


class EmergingSkillResponse(BaseModel):
    id: str
    name: str
    occurrences: int
    first_seen: str
    suggested_category: str
    suggested_domain: Optional[str] = None
    confidence: float
    sample_context: str
    status: str


class ApproveEmergingRequest(BaseModel):
    name: str
    domain: Optional[str] = "Software Engineering"
    category: Optional[str] = "Emerging Tech"
    aliases: Optional[List[str]] = None
