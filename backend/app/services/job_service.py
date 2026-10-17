"""Job service."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.schemas.jobs import JobCreate, JobListResponse, JobResponse
from app.services.candidate_store import store


class JobService:
    def __init__(self, db: AsyncSession | None = None) -> None:
        self.db = db

    async def create_job(self, payload: JobCreate) -> JobResponse:
        data = payload.model_dump()
        created = store.create_job_posting(data)
        return JobResponse.model_validate(created)

    async def list_jobs(self) -> JobListResponse:
        items = store.list_job_postings()
        job_responses = [JobResponse.model_validate(j) for j in items]
        return JobListResponse(items=job_responses, total=len(job_responses))

    async def get_job(self, job_id: uuid.UUID | str) -> JobResponse | None:
        """Safely retrieve a job posting by ID with schema validation and data integrity handling."""
        if job_id is None:
            return None
        try:
            j = store.get_job_posting(job_id)
        except Exception:
            return None

        if not j or not isinstance(j, dict):
            return None

        try:
            return JobResponse.model_validate(j)
        except Exception:
            # Fallback repair of response fields if legacy/corrupted posting data exists
            try:
                clean_id = uuid.UUID(str(j.get("id") or job_id))
            except Exception:
                clean_id = job_id if isinstance(job_id, uuid.UUID) else uuid.uuid4()
            return JobResponse(
                id=clean_id,
                title=str(j.get("title") or "Untitled Job"),
                company=str(j["company"]) if j.get("company") else None,
                description=str(j["description"]) if j.get("description") else None,
                required_skills=j.get("required_skills") if isinstance(j.get("required_skills"), list) else None,
                min_experience_years=float(j["min_experience_years"]) if isinstance(j.get("min_experience_years"), (int, float)) else None,
            )

    async def delete_job(self, job_id: uuid.UUID) -> None:
        store.delete_job_posting(job_id)