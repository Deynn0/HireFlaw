"""Pydantic schemas — Resume."""

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ParseJobResponse(BaseModel):
    job_id: uuid.UUID
    status: str
    candidate_id: Optional[uuid.UUID] = None
    processing_time_ms: Optional[int] = None
    estimated_seconds: Optional[int] = None
    error: Optional[str] = None
    parsed_data: Optional[dict] = None
    validation: Optional[dict] = None

    model_config = {"from_attributes": True}


class BatchJobResponse(BaseModel):
    batch_id: uuid.UUID
    file_count: int
    status: str
    completed: int = 0
    failed: int = 0

    model_config = {"from_attributes": True}
