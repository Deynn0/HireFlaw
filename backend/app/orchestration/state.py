"""LangGraph state definition."""

from typing import Any

from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Shared mutable state passed between LangGraph nodes."""

    job_id: str
    file_path: str
    file_type: str

    # Parser output
    raw_text: str | None
    parsed_resume: dict[str, Any] | None

    # Skill normaliser output
    normalised_skills: list[dict[str, Any]] | None
    emerging_skills: list[str] | None

    # Embedding output
    candidate_embedding: list[float] | None

    # Persist output
    candidate_id: str | None

    # Control
    error: str | None
    status: str  # queued | processing | completed | failed
