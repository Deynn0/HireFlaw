"""Pydantic schemas — Candidate."""

import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel


class LocationSchema(BaseModel):
    city: str | None = None
    country: str | None = None
    remote: bool = False


class CandidateResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    phone: str | None = None
    linkedin: str | None = None
    location: LocationSchema | None = None
    summary: str | None = None
    years_experience: float | None = None
    created_at: datetime
    skills: list[str] | None = None
    experience: list[dict[str, Any]] | None = None
    education: list[dict[str, Any]] | None = None
    validation: dict[str, Any] | None = None

    model_config = {"from_attributes": True}


class CandidateListResponse(BaseModel):
    items: list[CandidateResponse]
    total: int
    page: int
    page_size: int
