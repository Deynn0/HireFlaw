"""Pydantic schemas — Resume."""

import uuid
from typing import Any

from pydantic import BaseModel


class ParseJobResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    candidate_id: uuid.UUID | None = None
    candidate_name: str | None = None
    filename: str | None = None
    file_type: str | None = None
    created_at: str | None = None
    processing_time_ms: int | None = None
    estimated_seconds: int | None = None
    error: str | None = None
    parsed_data: dict[str, Any] | None = None
    validation: dict[str, Any] | None = None

    model_config = {"from_attributes": True}


class ParseJobUpdate(BaseModel):
    status: str | None = None
    error: str | None = None
    processing_time_ms: int | None = None
    estimated_seconds: int | None = None
    candidate_id: uuid.UUID | None = None
    candidate_name: str | None = None
    parsed_data: dict[str, Any] | None = None
    validation: dict[str, Any] | None = None

    model_config = {"from_attributes": True}



class BatchJobResponse(BaseModel):
    batch_id: uuid.UUID
    file_count: int
    status: str
    completed: int = 0
    failed: int = 0

    model_config = {"from_attributes": True}
