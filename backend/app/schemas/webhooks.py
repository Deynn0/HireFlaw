"""Pydantic schemas — Webhooks."""

from typing import Any

from pydantic import BaseModel


class WebhookEventPayload(BaseModel):
    event: str
    job_id: str
    status: str
    data: dict[str, Any] | None = None
