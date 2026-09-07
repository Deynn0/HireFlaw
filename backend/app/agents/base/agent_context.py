"""Shared context injected into every agent at construction time."""

from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class AgentContext:
    """Carries shared resources and request-scoped metadata."""

    job_id: str
    settings: Any  # app.config.settings.Settings
    db_session: Optional[Any] = None
    embedding_service: Optional[Any] = None
    extra: Dict[str, Any] = None

    def __post_init__(self) -> None:
        if self.extra is None:
            self.extra = {}
