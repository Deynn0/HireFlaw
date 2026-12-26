"""Pydantic schemas — Jobs."""

import uuid
from typing import Any

from pydantic import BaseModel


class JobCreate(BaseModel):
    title: str
    company: str | None = None
    description: str | None = None
    required_skills: list[dict[str, Any]] | None = None
    min_experience_years: float | None = None


class JobResponse(JobCreate):
    id: uuid.UUID

    model_config = {"from_attributes": True}


class JobListResponse(BaseModel):
    items: list[JobResponse]
    total: int
