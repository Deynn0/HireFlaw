"""Pydantic schemas — Jobs."""

import uuid
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class JobCreate(BaseModel):
    title: str
    company: Optional[str] = None
    description: Optional[str] = None
    required_skills: Optional[List[Dict[str, Any]]] = None
    min_experience_years: Optional[float] = None


class JobResponse(JobCreate):
    id: uuid.UUID

    model_config = {"from_attributes": True}


class JobListResponse(BaseModel):
    items: List[JobResponse]
    total: int
