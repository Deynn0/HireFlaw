"""Pydantic schemas — Webhooks."""

from typing import Any, Dict, Optional

from pydantic import BaseModel


class WebhookEventPayload(BaseModel):
    event: str
    job_id: str
    status: str
    data: Optional[Dict[str, Any]] = None
