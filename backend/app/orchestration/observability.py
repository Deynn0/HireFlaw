"""Observability — LangSmith tracing and structured metrics."""

import os

import structlog

logger = structlog.get_logger(__name__)


def configure_tracing() -> None:
    """Enable LangSmith tracing if API key is present."""
    api_key = os.getenv("LANGCHAIN_API_KEY")
    if api_key:
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_PROJECT"] = "resumeparse"
        logger.info("langsmith_tracing_enabled")
    else:
        logger.info("langsmith_tracing_disabled")


def log_pipeline_metrics(job_id: str, elapsed_ms: float, status: str) -> None:
    logger.info(
        "pipeline_metrics",
        job_id=job_id,
        elapsed_ms=elapsed_ms,
        status=status,
    )
