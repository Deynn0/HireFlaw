"""Fallback strategies for agent failures."""

from typing import Any

import structlog

from app.orchestration.state import AgentState

logger = structlog.get_logger(__name__)


async def partial_result_fallback(state: AgentState) -> AgentState:
    """Return whatever partial data was collected before the failure."""
    logger.warning("fallback_triggered", job_id=state["job_id"])
    state["status"] = "partial"
    return state


async def rule_based_parse_fallback(raw_text: str) -> dict[str, Any]:
    """Simple regex-based extraction when LLM is unavailable."""
    import re
    email_match = re.search(r"[\w.+-]+@[\w-]+\.\w+", raw_text)
    phone_match = re.search(r"[\+\d][\d\s\-().]{7,15}", raw_text)
    return {
        "email": email_match.group() if email_match else None,
        "phone": phone_match.group() if phone_match else None,
    }
