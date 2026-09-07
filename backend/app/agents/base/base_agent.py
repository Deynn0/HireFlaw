"""Abstract base class for all ResumeParse agents."""

import abc
import time
from typing import Any

import structlog

from app.agents.base.agent_context import AgentContext
from app.agents.base.agent_result import AgentResult

logger = structlog.get_logger(__name__)


class BaseAgent(abc.ABC):
    """All agents inherit from this class."""

    name: str = "base_agent"

    def __init__(self, context: AgentContext) -> None:
        self.context = context
        self._log = logger.bind(agent=self.name)

    @abc.abstractmethod
    async def run(self, **kwargs: Any) -> AgentResult:
        """Execute the agent's primary task."""

    async def execute(self, **kwargs: Any) -> AgentResult:
        """Wrapper that adds timing and structured logging."""
        self._log.info("agent_started")
        start = time.perf_counter()
        try:
            result = await self.run(**kwargs)
            elapsed = (time.perf_counter() - start) * 1000
            self._log.info("agent_completed", elapsed_ms=round(elapsed, 2), success=result.success)
            return result
        except Exception as exc:
            elapsed = (time.perf_counter() - start) * 1000
            self._log.error("agent_failed", error=str(exc), elapsed_ms=round(elapsed, 2))
            return AgentResult(success=False, error=str(exc))
