"""LangGraph node implementations."""

import structlog

from app.orchestration.state import AgentState

logger = structlog.get_logger(__name__)


async def parse_resume_node(state: AgentState) -> AgentState:
    """Node: parse raw resume file."""
    try:
        from app.agents.base.agent_context import AgentContext
        from app.agents.parser.parser_agent import ParserAgent
        from app.config.settings import settings

        ctx = AgentContext(job_id=state["job_id"], settings=settings)
        agent = ParserAgent(ctx)
        result = await agent.execute(file_path=state["file_path"], file_type=state["file_type"])

        if not result.success or result.data is None:
            return {**state, "error": result.error or "Parsing failed", "status": "failed"}

        return {
            **state,
            "raw_text": result.data["raw_text"],
            "parsed_resume": result.data["parsed_resume"],
            "status": "processing",
        }
    except Exception as exc:
        logger.error("parse_node_error", error=str(exc))
        return {**state, "error": str(exc), "status": "failed"}


async def normalize_skills_node(state: AgentState) -> AgentState:
    """Node: normalise extracted skills."""
    try:
        from app.agents.base.agent_context import AgentContext
        from app.agents.skill_normalizer.skill_agent import SkillAgent
        from app.config.settings import settings

        parsed_resume = state.get("parsed_resume") or {}
        raw_skills = parsed_resume.get("skills", [])
        exp_text = str(parsed_resume.get("experience", ""))

        ctx = AgentContext(job_id=state["job_id"], settings=settings)
        agent = SkillAgent(ctx)
        result = await agent.execute(raw_skills=raw_skills, experience_text=exp_text)

        if not result.success or result.data is None:
            return {**state, "error": result.error or "Skill normalization failed", "status": "failed"}

        return {
            **state,
            "normalised_skills": result.data["normalised_skills"],
            "emerging_skills": result.data["emerging_skills"],
        }
    except Exception as exc:
        return {**state, "error": str(exc), "status": "failed"}


async def generate_embeddings_node(state: AgentState) -> AgentState:
    """Node: encode candidate profile into a dense vector."""
    # Placeholder — real implementation calls EmbeddingService
    state["candidate_embedding"] = [0.0] * 384
    return state


async def persist_node(state: AgentState) -> AgentState:
    """Node: save structured candidate data to PostgreSQL + ChromaDB / store."""
    import uuid

    from app.services.candidate_store import store

    parsed = state.get("parsed_resume") or {}
    skills = state.get("normalised_skills") or parsed.get("skills", [])
    if isinstance(skills, list) and skills and isinstance(skills[0], dict):
        skills = [s.get("canonical_name") or s.get("raw") for s in skills]

    from app.agents.parser.extraction import calculate_years_experience

    exp_data = parsed.get("experience") or []
    years_exp = parsed.get("years_experience")
    if years_exp is None or not isinstance(years_exp, (int, float)):
        years_exp = calculate_years_experience(exp_data)

    cid = uuid.uuid4()
    candidate_record = {
        "id": cid,
        "name": parsed.get("name") or "Candidate Profile",
        "email": parsed.get("email") or f"candidate-{cid.hex[:6]}@example.com",
        "phone": parsed.get("phone") or "",
        "linkedin": parsed.get("linkedin") or "",
        "location": parsed.get("location") or {"city": "Remote", "country": "", "remote": True},
        "summary": parsed.get("summary") or "Parsed candidate resume profile.",
        "years_experience": years_exp,
        "skills": skills,
        "experience": exp_data,
        "education": parsed.get("education", []),
        "projects": parsed.get("projects", []),
        "validation": parsed.get("validation") or {},
    }
    store.add_candidate(candidate_record)

    state["status"] = "completed"
    state["candidate_id"] = str(cid)
    return state


async def notify_failure_node(state: AgentState) -> AgentState:
    """Node: log failure and optionally fire webhook."""
    logger.error("pipeline_failed", job_id=state["job_id"], error=state.get("error"))
    state["status"] = "failed"
    return state
