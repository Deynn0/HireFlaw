"""Queue helpers — priority task dispatch."""
from app.workers.tasks import parse_resume_task


def enqueue_parse(
    job_id: str,
    file_path: str,
    file_type: str,
    priority: int = 5,
    webhook_url: str | None = None,
) -> None:
    parse_resume_task.apply_async(
        args=[job_id, file_path, file_type, webhook_url],
        priority=priority,
        task_id=str(job_id),
    )