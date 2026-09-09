"""Pydantic schemas — Candidate."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, EmailStr


class LocationSchema(BaseModel):
    city: Optional[str] = None
    country: Optional[str] = None
    remote: bool = False


class CandidateResponse(BaseModel):
    id: uuid.UUID
    name: str
    email: str
    phone: Optional[str] = None
    linkedin: Optional[str] = None
    location: Optional[LocationSchema] = None
    summary: Optional[str] = None
    years_experience: Optional[float] = None
    created_at: datetime
    skills: Optional[List[str]] = None
    experience: Optional[List[dict]] = None
    education: Optional[List[dict]] = None
    validation: Optional[dict] = None

    model_config = {"from_attributes": True}


class CandidateListResponse(BaseModel):
    items: List[CandidateResponse]
    total: int
    page: int
    page_size: int
