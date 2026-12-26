"""Celery task definitions."""
import asyncio

from app.workers.worker import celery_app


@celery_app.task(bind=True, max_retries=3, default_retry_delay=10)  # type: ignore[untyped-decorator]
def parse_resume_task(
    self: object,
    job_id: str,
    file_path: str,
    file_type: str,
    webhook_url: str | None = None,
) -> None:
    """Async resume parsing task."""
    try:
        from app.orchestration.graph import pipeline
        from app.orchestration.state import AgentState
        initial_state: AgentState = {
            'job_id': job_id, 'file_path': file_path, 'file_type': file_type,
            'raw_text': None, 'parsed_resume': None, 'normalised_skills': None,
            'emerging_skills': None, 'candidate_embedding': None,
            'candidate_id': None, 'error': None, 'status': 'processing',
        }
        asyncio.run(pipeline.ainvoke(initial_state))
    except Exception as exc:
        raise self.retry(exc=exc)  # type: ignore[attr-defined]

@celery_app.task  # type: ignore[untyped-decorator]
def batch_parse_task(batch_id: str, file_paths: list[str], webhook_url: str | None = None) -> None:
    """Dispatch individual parse tasks for each file in a batch."""
    for fp in file_paths:
        ext = fp.rsplit('.', 1)[-1].lower()
        parse_resume_task.delay(f'{batch_id}-{fp}', fp, ext, webhook_url)