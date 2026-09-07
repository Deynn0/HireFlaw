"""Conditional routing logic for the LangGraph pipeline."""

from app.orchestration.state import AgentState


def route_after_parse(state: AgentState) -> str:
    return "notify_failure" if state.get("status") == "failed" else "normalize_skills"


def route_after_normalize(state: AgentState) -> str:
    return "notify_failure" if state.get("status") == "failed" else "generate_embeddings"
