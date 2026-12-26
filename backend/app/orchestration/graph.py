"""LangGraph orchestration graph definition."""
from typing import Any

from langgraph.graph import END, StateGraph

from app.orchestration.nodes import (
    generate_embeddings_node,
    normalize_skills_node,
    notify_failure_node,
    parse_resume_node,
    persist_node,
)
from app.orchestration.routing import route_after_normalize, route_after_parse
from app.orchestration.state import AgentState


def build_graph() -> Any:
    graph = StateGraph(AgentState)

    graph.add_node("parse_resume", parse_resume_node)
    graph.add_node("normalize_skills", normalize_skills_node)
    graph.add_node("generate_embeddings", generate_embeddings_node)
    graph.add_node("persist", persist_node)
    graph.add_node("notify_failure", notify_failure_node)

    graph.set_entry_point("parse_resume")

    graph.add_conditional_edges("parse_resume", route_after_parse, {
        "normalize_skills": "normalize_skills",
        "notify_failure": "notify_failure",
    })

    graph.add_conditional_edges("normalize_skills", route_after_normalize, {
        "generate_embeddings": "generate_embeddings",
        "notify_failure": "notify_failure",
    })

    graph.add_edge("generate_embeddings", "persist")
    graph.add_edge("persist", END)
    graph.add_edge("notify_failure", END)

    return graph.compile()


pipeline = build_graph()
