"""Pydantic schemas — Skill and Taxonomy."""

from __future__ import annotations

import uuid

from pydantic import BaseModel


class SkillResponse(BaseModel):
    id: uuid.UUID | str
    name: str
    taxonomy_id: str | None = None
    category: str | None = None
    domain: str | None = None
    description: str | None = None
    parent_id: uuid.UUID | str | None = None
    aliases: list[str] | None = None

    model_config = {"from_attributes": True}


class SkillListResponse(BaseModel):
    items: list[SkillResponse]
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
    canonical_name: str | None = None
    matched_term: str | None = None
    skill: SkillResponse | None = None


class SubdomainHierarchyNode(BaseModel):
    subdomain: str
    count: int
    skills: list[SkillResponse]


class DomainHierarchyNode(BaseModel):
    domain: str
    count: int
    subdomains: list[SubdomainHierarchyNode]


class HierarchyTreeResponse(BaseModel):
    domains: list[DomainHierarchyNode]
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
    suggested_domain: str | None = None
    confidence: float
    sample_context: str
    status: str


class ApproveEmergingRequest(BaseModel):
    name: str
    domain: str | None = "Software Engineering"
    category: str | None = "Emerging Tech"
    aliases: list[str] | None = None
