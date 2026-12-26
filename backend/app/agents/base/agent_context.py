"""Shared context injected into every agent at construction time."""

from dataclasses import dataclass
from typing import Any


@dataclass
class AgentContext:
    """Carries shared resources and request-scoped metadata."""

    job_id: str
    settings: Any  # app.config.settings.Settings
    db_session: Any | None = None
    embedding_service: Any | None = None
    extra: dict[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.extra is None:
            self.extra = {}
