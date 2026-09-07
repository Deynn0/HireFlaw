"""LangGraph state definition."""

from typing import Any, Dict, List, Optional
from typing_extensions import TypedDict


class AgentState(TypedDict):
    """Shared mutable state passed between LangGraph nodes."""

    job_id: str
    file_path: str
    file_type: str

    # Parser output
    raw_text: Optional[str]
    parsed_resume: Optional[Dict[str, Any]]

    # Skill normaliser output
    normalised_skills: Optional[List[Dict[str, Any]]]
    emerging_skills: Optional[List[str]]

    # Embedding output
    candidate_embedding: Optional[List[float]]

    # Persist output
    candidate_id: Optional[str]

    # Control
    error: Optional[str]
    status: str  # queued | processing | completed | failed
