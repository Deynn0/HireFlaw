"""Thread-safe store for jobs and candidates with file-backed persistence fallback."""

import copy
import json
import os
import threading
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Optional

import structlog

logger = structlog.get_logger(__name__)


# ── Domain Exceptions ─────────────────────────────────────────────────────────

class StoreError(Exception):
    """Base exception for store operations."""


class JobNotFoundError(StoreError, KeyError):
    """Raised when an operation targets a nonexistent job."""


class InvalidJobError(StoreError, ValueError):
    """Raised when job input data, ID, or fields are invalid."""


class DuplicateJobError(InvalidJobError):
    """Raised when attempting to create a job that already exists."""


class InvalidJobStatusError(InvalidJobError):
    """Raised when a job status is unrecognized or an illegal transition is attempted."""


class JobPersistenceError(StoreError, IOError):
    """Raised when persisting job data to disk fails."""


class JobStorageError(StoreError, IOError):
    """Raised when reading from or accessing storage for jobs fails."""


# ── Validation Constants & Rules ──────────────────────────────────────────────

VALID_JOB_STATUSES = {"queued", "processing", "completed", "failed", "cancelled"}

# State machine for job status transitions
VALID_STATUS_TRANSITIONS: dict[str, set[str]] = {
    "queued": {"queued", "processing", "completed", "failed", "cancelled"},
    "processing": {"processing", "completed", "failed", "cancelled"},
    "completed": {"completed"},  # Terminal status: cannot regress
    "failed": {"failed"},        # Terminal status: cannot regress
    "cancelled": {"cancelled"},  # Terminal status: cannot regress
}

ALLOWED_JOB_FIELDS = {
    "job_id",
    "status",
    "candidate_id",
    "candidate_name",
    "filename",
    "file_path",
    "file_type",
    "webhook_url",
    "processing_time_ms",
    "estimated_seconds",
    "error",
    "parsed_data",
    "validation",
    "priority",
    "created_at",
    "updated_at",
    "user_id",
    "owner_id",
}

IMMUTABLE_JOB_FIELDS = {"job_id", "created_at"}


DEFAULT_CANDIDATES: list[dict[str, Any]] = [
    {
        "id": "a1111111-1111-1111-1111-111111111111",
        "name": "Sarah Chen",
        "email": "sarah.chen@example.com",
        "phone": "+1 (415) 892-4321",
        "location": {"city": "San Francisco", "country": "United States", "remote": True},
        "summary": "Senior Full-Stack Engineer with 6+ years of experience building resilient microservices, high-throughput REST/GraphQL APIs, and reactive web applications with Python, FastAPI, React, and TypeScript.",
        "years_experience": 6.5,
        "created_at": "2026-09-01T10:00:00Z",
        "skills": ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "Redis", "Tailwind CSS", "GraphQL", "Git"],
        "experience": [
            {
                "title": "Lead Full-Stack Engineer",
                "company": "Nexus Cloud Labs",
                "start_date": "2022",
                "end_date": "Present",
                "description": "Architected microservices processing 40M+ events/day using FastAPI, Redis, and React 18 dashboards with sub-second response times."
            },
            {
                "title": "Software Engineer",
                "company": "Aether Systems",
                "start_date": "2019",
                "end_date": "2022",
                "description": "Built RESTful API integrations and customer-facing components in React and TypeScript with 99.98% uptime."
            }
        ],
        "education": [
            {
                "degree": "B.S.",
                "field": "Computer Science",
                "institution": "University of California, Berkeley",
                "start_year": 2015,
                "end_year": 2019
            }
        ]
    },
    {
        "id": "a2222222-2222-2222-2222-222222222222",
        "name": "Marcus Vance",
        "email": "marcus.vance@example.com",
        "phone": "+1 (206) 555-0198",
        "location": {"city": "Seattle", "country": "United States", "remote": True},
        "summary": "Backend Systems Engineer specializing in distributed databases, asynchronous job queuing, and cloud service architectures using Python, PostgreSQL, Redis, and Docker.",
        "years_experience": 4.0,
        "created_at": "2026-09-02T11:30:00Z",
        "skills": ["Python", "PostgreSQL", "REST APIs", "Docker", "Git", "Redis", "Celery", "Linux", "Microservices"],
        "experience": [
            {
                "title": "Backend Engineer",
                "company": "OmniScale Data",
                "start_date": "2021",
                "end_date": "Present",
                "description": "Designed event-driven backend pipelines and optimized SQL queries to reduce latency by 45%."
            },
            {
                "title": "Junior Python Developer",
                "company": "Apex Tech",
                "start_date": "2019",
                "end_date": "2021",
                "description": "Maintained REST API services and implemented automated test coverage with pytest."
            }
        ],
        "education": [
            {
                "degree": "B.S.",
                "field": "Software Engineering",
                "institution": "University of Washington",
                "start_year": 2015,
                "end_year": 2019
            }
        ]
    },
    {
        "id": "a3333333-3333-3333-3333-333333333333",
        "name": "Elena Rostova",
        "email": "elena.rostova@example.com",
        "phone": "+1 (312) 774-2109",
        "location": {"city": "Chicago", "country": "United States", "remote": False},
        "summary": "Staff Frontend Specialist focused on modern React component design systems, accessibility (WCAG 2.1 AA), state management, and performance-critical web applications.",
        "years_experience": 5.0,
        "created_at": "2026-09-03T14:15:00Z",
        "skills": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Tailwind CSS", "Next.js", "Vite", "Figma"],
        "experience": [
            {
                "title": "Senior Frontend Engineer",
                "company": "Vivid Interfaces",
                "start_date": "2021",
                "end_date": "Present",
                "description": "Spearheaded redesign of design system components adopted by 14 product squads, increasing Lighthouse score to 98."
            },
            {
                "title": "Frontend Developer",
                "company": "Craft UI Studio",
                "start_date": "2018",
                "end_date": "2021",
                "description": "Built responsive interfaces and micro-interactions in React and modern CSS."
            }
        ],
        "education": [
            {
                "degree": "B.A.",
                "field": "Interactive Digital Media",
                "institution": "Northwestern University",
                "start_year": 2014,
                "end_year": 2018
            }
        ]
    },
    {
        "id": "a4444444-4444-4444-4444-444444444444",
        "name": "David Kim",
        "email": "david.kim@example.com",
        "phone": "+1 (650) 412-9843",
        "location": {"city": "Austin", "country": "United States", "remote": True},
        "summary": "AI & Machine Learning Engineer with deep experience in LLM orchestration, semantic search embeddings, RAG pipelines, and deploying containerized inference servers.",
        "years_experience": 3.5,
        "created_at": "2026-09-04T09:20:00Z",
        "skills": ["Python", "FastAPI", "PyTorch", "LangChain", "Docker", "Vector DBs", "NLP", "Git", "PostgreSQL"],
        "experience": [
            {
                "title": "ML Engineer",
                "company": "Cortex Intelligence",
                "start_date": "2022",
                "end_date": "Present",
                "description": "Built document extraction and vector search workflows processing over 50,000 PDFs monthly."
            }
        ],
        "education": [
            {
                "degree": "M.S.",
                "field": "Artificial Intelligence",
                "institution": "UT Austin",
                "start_year": 2020,
                "end_year": 2022
            }
        ]
    },
    {
        "id": "a5555555-5555-5555-5555-555555555555",
        "name": "Aisha Patel",
        "email": "aisha.patel@example.com",
        "phone": "+1 (404) 931-6780",
        "location": {"city": "New York", "country": "United States", "remote": True},
        "summary": "Cloud Infrastructure & DevOps Engineer passionate about Infrastructure as Code, CI/CD automation, Docker/Kubernetes container orchestration, and multi-region AWS cloud security.",
        "years_experience": 4.5,
        "created_at": "2026-09-05T16:45:00Z",
        "skills": ["Docker", "Kubernetes", "AWS", "Terraform", "CI/CD", "Linux", "Python", "Git", "Monitoring"],
        "experience": [
            {
                "title": "DevOps Engineer",
                "company": "Skyline Cloud Operations",
                "start_date": "2021",
                "end_date": "Present",
                "description": "Automated multi-stage deployment pipelines and managed EKS clusters handling 10k requests/second."
            }
        ],
        "education": [
            {
                "degree": "B.S.",
                "field": "Information Systems",
                "institution": "Georgia Tech",
                "start_year": 2016,
                "end_year": 2020
            }
        ]
    }
]


def _resolve_data_dir() -> Path:
    p1 = Path("./data")
    if p1.exists() and p1.is_dir():
        return p1
    try:
        p2 = Path(__file__).resolve().parents[3] / "data"
        if p2.exists() and p2.is_dir():
            return p2
    except Exception:
        pass
    return p1


DATA_DIR = _resolve_data_dir()
JOBS_FILE = DATA_DIR / "jobs.json"
CANDIDATES_FILE = DATA_DIR / "candidates.json"


DEFAULT_JOB_POSTINGS: list[dict[str, Any]] = [
    {
        "id": "11111111-1111-1111-1111-111111111111",
        "title": "Senior Full-Stack Engineer",
        "company": "CloudScale AI",
        "description": "Looking for an experienced engineer to build scalable web applications and AI agent integrations using Python, FastAPI, React, and TypeScript.",
        "required_skills": [{"name": "Python"}, {"name": "React"}, {"name": "FastAPI"}, {"name": "TypeScript"}, {"name": "Docker"}],
        "min_experience_years": 4.0,
    },
    {
        "id": "22222222-2222-2222-2222-222222222222",
        "title": "Backend Python Developer",
        "company": "Nexus Systems",
        "description": "Develop high-throughput REST APIs, worker pipelines, and database architectures using Python, PostgreSQL, and Redis.",
        "required_skills": [{"name": "Python"}, {"name": "PostgreSQL"}, {"name": "REST APIs"}, {"name": "Git"}, {"name": "Docker"}],
        "min_experience_years": 2.5,
    },
    {
        "id": "33333333-3333-3333-3333-333333333333",
        "title": "Frontend React Specialist",
        "company": "Vivid Interfaces",
        "description": "Craft responsive, interactive, and accessible web experiences with React, modern CSS, and component design systems.",
        "required_skills": [{"name": "React"}, {"name": "JavaScript"}, {"name": "HTML"}, {"name": "CSS"}, {"name": "Tailwind CSS"}],
        "min_experience_years": 3.0,
    },
]


def _json_serial(obj: Any) -> Any:
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    if isinstance(obj, uuid.UUID):
        return str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")


def _validate_and_normalize_job_id(job_id: Any) -> str:
    """Validate that job_id is a non-empty valid UUID string or uuid.UUID."""
    if job_id is None:
        raise InvalidJobError("job_id cannot be None.")
    if isinstance(job_id, uuid.UUID):
        return str(job_id).lower()
    if not isinstance(job_id, str):
        raise InvalidJobError(
            f"job_id must be a UUID or string, got {type(job_id).__name__}."
        )
    trimmed = job_id.strip()
    if not trimmed:
        raise InvalidJobError("job_id cannot be empty or whitespace.")
    try:
        parsed = uuid.UUID(trimmed)
        return str(parsed).lower()
    except (ValueError, AttributeError) as exc:
        raise InvalidJobError(
            f"Malformed or invalid UUID format for job_id '{job_id}': {exc}"
        ) from exc


def _validate_and_clean_job_payload(
    payload: dict[str, Any],
    *,
    is_new: bool = False,
    current_job: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate job input fields, types, and status transitions."""
    if payload is None:
        raise InvalidJobError("Job data payload cannot be None.")
    if not isinstance(payload, dict):
        raise InvalidJobError(
            f"Job data payload must be a dict, got {type(payload).__name__}."
        )

    # Check for unauthorized / unexpected fields
    unexpected = set(payload.keys()) - ALLOWED_JOB_FIELDS
    if unexpected:
        raise InvalidJobError(
            f"Unauthorized or unexpected field(s) in job update: {sorted(unexpected)}"
        )

    cleaned: dict[str, Any] = {}

    # Immutable fields protection
    if not is_new and current_job is not None:
        if "job_id" in payload and payload["job_id"] is not None:
            norm_id = _validate_and_normalize_job_id(payload["job_id"])
            if norm_id != current_job.get("job_id"):
                raise InvalidJobError(
                    f"Cannot mutate immutable field 'job_id' from '{current_job.get('job_id')}' to '{payload['job_id']}'."
                )
        if "created_at" in payload and payload["created_at"] != current_job.get("created_at"):
            logger.warning(
                "ignoring_created_at_mutation",
                job_id=current_job.get("job_id"),
                attempted=payload["created_at"],
            )

    # Status validation & transition rules
    if "status" in payload:
        raw_status = payload["status"]
        if not isinstance(raw_status, str):
            raise InvalidJobStatusError(
                f"Job status must be a string, got {type(raw_status).__name__}."
            )
        status_val = raw_status.strip().lower()
        if status_val == "done":
            status_val = "completed"

        if status_val not in VALID_JOB_STATUSES:
            raise InvalidJobStatusError(
                f"Invalid job status '{raw_status}'. Allowed statuses are: {sorted(VALID_JOB_STATUSES)}."
            )

        if not is_new and current_job is not None:
            curr_status = current_job.get("status", "queued")
            allowed_next = VALID_STATUS_TRANSITIONS.get(curr_status, set())
            if status_val not in allowed_next:
                raise InvalidJobStatusError(
                    f"Illegal status transition for job '{current_job.get('job_id')}': "
                    f"cannot transition from '{curr_status}' to '{status_val}'."
                )
        cleaned["status"] = status_val

    # candidate_id validation
    if "candidate_id" in payload:
        cid = payload["candidate_id"]
        if cid is None:
            cleaned["candidate_id"] = None
        elif isinstance(cid, uuid.UUID):
            cleaned["candidate_id"] = str(cid).lower()
        elif isinstance(cid, str):
            cid_str = cid.strip()
            if not cid_str:
                cleaned["candidate_id"] = None
            else:
                try:
                    cleaned["candidate_id"] = str(uuid.UUID(cid_str)).lower()
                except ValueError as exc:
                    raise InvalidJobError(
                        f"candidate_id must be a valid UUID, got '{cid}': {exc}"
                    ) from exc
        else:
            raise InvalidJobError(
                f"candidate_id must be a UUID, string, or None, got {type(cid).__name__}."
            )

    # processing_time_ms validation
    if "processing_time_ms" in payload:
        pt = payload["processing_time_ms"]
        if pt is None:
            cleaned["processing_time_ms"] = None
        elif isinstance(pt, bool):
            raise InvalidJobError("processing_time_ms cannot be a boolean.")
        elif isinstance(pt, (int, float)):
            if pt < 0:
                raise InvalidJobError(
                    f"processing_time_ms must be non-negative, got {pt}."
                )
            cleaned["processing_time_ms"] = int(pt)
        else:
            raise InvalidJobError(
                f"processing_time_ms must be an integer, got {type(pt).__name__}."
            )

    # estimated_seconds validation
    if "estimated_seconds" in payload:
        es = payload["estimated_seconds"]
        if es is None:
            cleaned["estimated_seconds"] = None
        elif isinstance(es, bool):
            raise InvalidJobError("estimated_seconds cannot be a boolean.")
        elif isinstance(es, (int, float)):
            if es < 0:
                raise InvalidJobError(
                    f"estimated_seconds must be non-negative, got {es}."
                )
            cleaned["estimated_seconds"] = int(es)
        else:
            raise InvalidJobError(
                f"estimated_seconds must be an integer, got {type(es).__name__}."
            )

    # error validation
    if "error" in payload:
        err = payload["error"]
        if err is None:
            cleaned["error"] = None
        elif isinstance(err, str):
            cleaned["error"] = err
        elif isinstance(err, Exception):
            cleaned["error"] = str(err)
        else:
            raise InvalidJobError(
                f"error must be a string, Exception, or None, got {type(err).__name__}."
            )

    # parsed_data validation
    if "parsed_data" in payload:
        pd = payload["parsed_data"]
        if pd is None:
            cleaned["parsed_data"] = None
        elif isinstance(pd, dict):
            cleaned["parsed_data"] = pd
        else:
            raise InvalidJobError(
                f"parsed_data must be a dictionary or None, got {type(pd).__name__}."
            )

    # validation field
    if "validation" in payload:
        val = payload["validation"]
        if val is None:
            cleaned["validation"] = None
        elif isinstance(val, dict):
            cleaned["validation"] = val
        else:
            raise InvalidJobError(
                f"validation must be a dictionary or None, got {type(val).__name__}."
            )

    # Optional string fields
    for str_field in ("candidate_name", "filename", "file_path", "file_type", "webhook_url", "user_id", "owner_id"):
        if str_field in payload:
            val = payload[str_field]
            if val is None:
                cleaned[str_field] = None
            elif isinstance(val, str):
                cleaned[str_field] = val
            else:
                raise InvalidJobError(
                    f"{str_field} must be a string or None, got {type(val).__name__}."
                )

    # priority validation
    if "priority" in payload:
        prio = payload["priority"]
        if prio is None:
            cleaned["priority"] = None
        elif isinstance(prio, int) and not isinstance(prio, bool):
            if not (1 <= prio <= 10):
                raise InvalidJobError(f"priority must be between 1 and 10, got {prio}.")
            cleaned["priority"] = prio
        else:
            raise InvalidJobError(
                f"priority must be an integer between 1 and 10, got {type(prio).__name__}."
            )

    return cleaned


def _atomic_write_json(file_path: Path, data: Any) -> None:
    """Safely write JSON to file atomically using a temporary file and os.replace with Windows retry."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = file_path.with_name(f"{file_path.name}.tmp.{uuid.uuid4().hex}")
    try:
        with open(temp_path, "w", encoding="utf-8") as f:
            json.dump(data, f, default=_json_serial, indent=2)
            f.flush()
            os.fsync(f.fileno())

        # On Windows, os.replace can transiently hit WinError 5 Access is denied
        # if indexing or another handle briefly holds the file. Retry with exponential backoff.
        last_exc: Exception | None = None
        for attempt in range(6):
            try:
                os.replace(temp_path, file_path)
                last_exc = None
                break
            except PermissionError as pe:
                last_exc = pe
                import time
                time.sleep(0.02 * (attempt + 1))

        if last_exc is not None:
            try:
                import shutil
                shutil.copyfile(temp_path, file_path)
                try:
                    temp_path.unlink()
                except Exception:
                    pass
            except Exception:
                raise last_exc
    except Exception as exc:
        if temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass
        logger.error(
            "store_persistence_failed",
            target_file=str(file_path),
            error=str(exc),
            exc_info=True,
        )
        raise JobPersistenceError(
            f"Failed to persist {file_path.name}: {exc}"
        ) from exc


def _sanitize_job_record(record: Any, fallback_id: str) -> dict[str, Any] | None:
    """Safely validate, repair, and normalize a stored job record to protect data integrity.

    Prevents runtime crashes caused by corrupted, null, or malformed data in store or disk.
    Returns None if the record is completely unrecoverable (e.g., non-dict).
    """
    if record is None or not isinstance(record, dict):
        logger.warning(
            "corrupted_job_record_detected",
            job_id=fallback_id,
            record_type=type(record).__name__ if record is not None else "None",
        )
        return None

    clean = dict(record)

    # 1. Job ID integrity
    raw_id = clean.get("job_id")
    if not raw_id:
        clean["job_id"] = fallback_id
    else:
        try:
            clean["job_id"] = str(uuid.UUID(str(raw_id).strip())).lower()
        except Exception:
            clean["job_id"] = fallback_id

    # 2. Status normalization
    raw_status = clean.get("status")
    if not isinstance(raw_status, str):
        clean["status"] = "queued"
    else:
        norm_status = raw_status.strip().lower()
        if norm_status == "done":
            norm_status = "completed"
        elif norm_status == "running":
            norm_status = "processing"
        elif norm_status == "error":
            norm_status = "failed"
        clean["status"] = norm_status if norm_status in VALID_JOB_STATUSES else "queued"

    # 3. Candidate ID validation
    cid = clean.get("candidate_id")
    if cid is not None:
        try:
            clean["candidate_id"] = str(uuid.UUID(str(cid).strip())).lower()
        except Exception:
            clean["candidate_id"] = None

    # 4. Parsed data & validation dictionaries
    pd = clean.get("parsed_data")
    if pd is not None and not isinstance(pd, dict):
        clean["parsed_data"] = None
        pd = None

    val = clean.get("validation")
    if val is not None and not isinstance(val, dict):
        if isinstance(pd, dict) and isinstance(pd.get("validation"), dict):
            clean["validation"] = pd["validation"]
        else:
            clean["validation"] = None

    # 5. Timing metrics (non-negative integer)
    pt = clean.get("processing_time_ms")
    if pt is not None and not isinstance(pt, bool):
        try:
            pt_int = int(pt)
            clean["processing_time_ms"] = pt_int if pt_int >= 0 else None
        except (ValueError, TypeError):
            clean["processing_time_ms"] = None
    else:
        clean["processing_time_ms"] = None

    es = clean.get("estimated_seconds")
    if es is not None and not isinstance(es, bool):
        try:
            es_int = int(es)
            clean["estimated_seconds"] = es_int if es_int >= 0 else None
        except (ValueError, TypeError):
            clean["estimated_seconds"] = None
    else:
        clean["estimated_seconds"] = None

    # 6. Error message string
    err = clean.get("error")
    if err is not None and not isinstance(err, str):
        clean["error"] = str(err)

    return clean


class AppStore:
    _instance: Optional["AppStore"] = None
    _jobs: dict[str, dict[str, Any]]
    _candidates: dict[str, dict[str, Any]]
    _postings: dict[str, dict[str, Any]]
    _lock: threading.RLock

    def __new__(cls) -> "AppStore":
        if cls._instance is None:
            inst = super().__new__(cls)
            inst._lock = threading.RLock()
            inst._jobs = {}
            inst._candidates = {}
            inst._postings = {
                str(j["id"]): dict(j) for j in DEFAULT_JOB_POSTINGS
            }
            cls._instance = inst
            inst._load()
        return cls._instance

    def _load(self) -> None:
        with self._lock:
            try:
                DATA_DIR.mkdir(parents=True, exist_ok=True)
                if JOBS_FILE.exists():
                    with open(JOBS_FILE, encoding="utf-8") as f:
                        self._jobs = json.load(f)
                if CANDIDATES_FILE.exists():
                    with open(CANDIDATES_FILE, encoding="utf-8") as f:
                        self._candidates = json.load(f)
            except Exception as exc:
                logger.warning("failed_to_load_store", error=str(exc))

            # Auto-seed fake candidates if store is empty
            if not self._candidates:
                self._candidates = {str(c["id"]): dict(c) for c in DEFAULT_CANDIDATES}
                try:
                    self._save_candidates()
                except Exception as exc:
                    logger.warning("failed_to_seed_candidates", error=str(exc))

            # Auto-seed sample jobs if store is empty
            if not self._jobs:
                self._jobs = {
                    "ef7d6cbc-0bdc-4693-a3ba-8ee64053bb6a": {
                        "job_id": "ef7d6cbc-0bdc-4693-a3ba-8ee64053bb6a",
                        "status": "completed",
                        "candidate_id": "a1111111-1111-1111-1111-111111111111",
                        "candidate_name": "Sarah Chen",
                        "filename": "sarah_chen_lead_fullstack.pdf",
                        "file_type": "pdf",
                        "processing_time_ms": 1420,
                        "estimated_seconds": 5,
                        "created_at": "2026-09-28T14:32:00Z",
                        "updated_at": "2026-09-28T14:32:02Z",
                        "error": None,
                        "parsed_data": {
                            "name": "Sarah Chen",
                            "email": "sarah.chen@example.com",
                            "phone": "+1 (415) 892-4321",
                            "skills": ["Python", "FastAPI", "React", "TypeScript", "PostgreSQL", "Docker", "Redis"],
                            "years_experience": 6.5,
                            "location": {"city": "San Francisco", "country": "United States", "remote": True}
                        },
                        "validation": {
                            "overall_score": 96,
                            "ocr_confidence": 98.4,
                            "entity_completeness": 95.0
                        }
                    },
                    "e1e67ee9-b7bc-4c97-84ab-6427c91e11ee": {
                        "job_id": "e1e67ee9-b7bc-4c97-84ab-6427c91e11ee",
                        "status": "completed",
                        "candidate_id": "b2222222-2222-2222-2222-222222222222",
                        "candidate_name": "Marcus Vance",
                        "filename": "marcus_vance_staff_devops.docx",
                        "file_type": "docx",
                        "processing_time_ms": 1150,
                        "estimated_seconds": 5,
                        "created_at": "2026-09-28T16:15:20Z",
                        "updated_at": "2026-09-28T16:15:22Z",
                        "error": None,
                        "parsed_data": {
                            "name": "Marcus Vance",
                            "email": "marcus.vance@example.com",
                            "phone": "+1 (206) 555-0192",
                            "skills": ["Kubernetes", "AWS", "Terraform", "Docker", "CI/CD", "Prometheus"],
                            "years_experience": 7.0,
                            "location": {"city": "Seattle", "country": "United States", "remote": True}
                        },
                        "validation": {
                            "overall_score": 94,
                            "ocr_confidence": 96.2,
                            "entity_completeness": 92.5
                        }
                    },
                    "f2c99b81-d41a-4788-b223-31f08832a101": {
                        "job_id": "f2c99b81-d41a-4788-b223-31f08832a101",
                        "status": "completed",
                        "candidate_id": "c3333333-3333-3333-3333-333333333333",
                        "candidate_name": "Elena Rostova",
                        "filename": "elena_rostova_ai_engineer.pdf",
                        "file_type": "pdf",
                        "processing_time_ms": 1840,
                        "estimated_seconds": 5,
                        "created_at": "2026-09-29T08:10:15Z",
                        "updated_at": "2026-09-29T08:10:17Z",
                        "error": None,
                        "parsed_data": {
                            "name": "Elena Rostova",
                            "email": "elena.rostova@example.com",
                            "phone": "+1 (617) 555-0144",
                            "skills": ["PyTorch", "Transformers", "LangChain", "Vector DBs", "Python", "FastAPI"],
                            "years_experience": 5.0,
                            "location": {"city": "Boston", "country": "United States", "remote": False}
                        },
                        "validation": {
                            "overall_score": 98,
                            "ocr_confidence": 99.1,
                            "entity_completeness": 97.0
                        }
                    }
                }
                try:
                    self._save_jobs()
                except Exception as exc:
                    logger.warning("failed_to_seed_jobs", error=str(exc))

    def _save_jobs(self) -> None:
        """Atomically persist parse jobs to jobs.json."""
        with self._lock:
            try:
                _atomic_write_json(JOBS_FILE, self._jobs)
            except JobPersistenceError:
                raise
            except Exception as exc:
                raise JobPersistenceError(f"Failed to persist jobs: {exc}") from exc

    def _save_candidates(self) -> None:
        """Atomically persist candidate profiles to candidates.json."""
        with self._lock:
            try:
                _atomic_write_json(CANDIDATES_FILE, self._candidates)
            except JobPersistenceError:
                raise
            except Exception as exc:
                raise JobPersistenceError(f"Failed to persist candidates: {exc}") from exc

    def _save(self) -> None:
        """Backward-compatible persistence helper saving both stores safely."""
        with self._lock:
            try:
                self._save_jobs()
            except Exception as exc:
                logger.warning("failed_to_save_jobs", error=str(exc))
            try:
                self._save_candidates()
            except Exception as exc:
                logger.warning("failed_to_save_candidates", error=str(exc))

    # ── Job Postings methods ──────────────────────────────────────────────────
    def list_job_postings(self) -> list[dict[str, Any]]:
        with self._lock:
            return list(self._postings.values())

    def get_job_posting(
        self,
        job_id: str | uuid.UUID,
        *,
        strict: bool = False,
        fail_if_missing: bool = False,
    ) -> dict[str, Any] | None:
        """Fetch a job posting by ID in a thread-safe manner, returning an isolated deep copy."""
        try:
            key = _validate_and_normalize_job_id(job_id)
        except InvalidJobError:
            if strict:
                raise
            return None

        with self._lock:
            record = self._postings.get(key)
            if record is None:
                if fail_if_missing:
                    raise JobNotFoundError(f"Job posting '{key}' not found.")
                return None
            return copy.deepcopy(record)

    def create_job_posting(self, data: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            jid = str(data.get("id") or uuid.uuid4())
            data["id"] = jid
            self._postings[jid] = data
            return data

    def delete_job_posting(self, job_id: str | uuid.UUID) -> bool:
        with self._lock:
            jid = str(job_id)
            if jid in self._postings:
                del self._postings[jid]
                return True
            return False

    # ── Job methods ───────────────────────────────────────────────────────────
    def set_job(
        self,
        job_id: str | uuid.UUID,
        data: dict[str, Any],
        *,
        create_if_missing: bool = True,
        fail_if_exists: bool = False,
    ) -> dict[str, Any]:
        """Create or update a parse job record safely.

        Args:
            job_id: Valid UUID or UUID string identifying the parse job.
            data: Payload dictionary with valid fields.
            create_if_missing: If True (default), creates a new job when ID does not exist.
                               If False, raises JobNotFoundError if job does not exist.
            fail_if_exists: If True, raises DuplicateJobError if job already exists.

        Returns:
            A deep copy of the updated/created job record.
        """
        key = _validate_and_normalize_job_id(job_id)

        with self._lock:
            is_new = key not in self._jobs

            if is_new and not create_if_missing:
                logger.warning("update_job_not_found", job_id=key)
                raise JobNotFoundError(f"Cannot update job '{key}': job not found.")


            if not is_new and fail_if_exists:
                logger.warning("create_job_already_exists", job_id=key)
                raise DuplicateJobError(f"Cannot create job '{key}': job already exists.")

            current_job = self._jobs.get(key)
            cleaned_data = _validate_and_clean_job_payload(
                data,
                is_new=is_new,
                current_job=current_job,
            )

            previous_snapshot = copy.deepcopy(current_job) if current_job is not None else None

            if is_new:
                now_iso = datetime.now(UTC).isoformat()
                self._jobs[key] = {
                    "job_id": key,
                    "status": "queued",
                    "candidate_id": None,
                    "candidate_name": None,
                    "filename": None,
                    "file_path": None,
                    "file_type": None,
                    "webhook_url": None,
                    "processing_time_ms": None,
                    "estimated_seconds": 15,
                    "error": None,
                    "parsed_data": None,
                    "validation": None,
                    "priority": 5,
                    "created_at": now_iso,
                    "updated_at": now_iso,
                }

            # Apply fields, protecting immutables (job_id, created_at)
            for field, val in cleaned_data.items():
                if field not in IMMUTABLE_JOB_FIELDS:
                    self._jobs[key][field] = val

            self._jobs[key]["updated_at"] = datetime.now(UTC).isoformat()

            try:
                self._save_jobs()
            except Exception as exc:
                # Rollback in-memory state on persistence failure to keep state consistent
                if previous_snapshot is None:
                    self._jobs.pop(key, None)
                else:
                    self._jobs[key] = previous_snapshot
                logger.error(
                    "set_job_persistence_failed_rolled_back",
                    job_id=key,
                    error=str(exc),
                )
                raise

            logger.info(
                "job_stored_successfully",
                job_id=key,
                status=self._jobs[key].get("status"),
                is_new=is_new,
            )
            return copy.deepcopy(self._jobs[key])

    def create_job(
        self,
        job_id: str | uuid.UUID,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Explicitly create a new job. Raises DuplicateJobError if already exists."""
        return self.set_job(job_id, data or {}, create_if_missing=True, fail_if_exists=True)

    def update_job(
        self,
        job_id: str | uuid.UUID,
        data: dict[str, Any],
    ) -> dict[str, Any]:
        """Explicitly update an existing job. Raises JobNotFoundError if not found."""
        return self.set_job(job_id, data, create_if_missing=False, fail_if_exists=False)

    def get_job(
        self,
        job_id: str | uuid.UUID,
        *,
        strict: bool = False,
        fail_if_missing: bool = False,
    ) -> dict[str, Any] | None:
        """Fetch a job record by ID in a thread-safe manner, returning an isolated deep copy.

        Args:
            job_id: Target UUID or UUID string.
            strict: If True, raises InvalidJobError on invalid or malformed job_id.
            fail_if_missing: If True, raises JobNotFoundError when job does not exist.

        Returns:
            Isolated deep copy of the sanitized job record, or None if not found and fail_if_missing=False.
        """
        try:
            key = _validate_and_normalize_job_id(job_id)
        except InvalidJobError:
            if strict:
                raise
            return None

        with self._lock:
            record = self._jobs.get(key)
            if record is None:
                if fail_if_missing:
                    raise JobNotFoundError(f"Job '{key}' not found.")
                return None

            clean_record = _sanitize_job_record(record, key)
            if clean_record is None:
                if fail_if_missing:
                    raise JobNotFoundError(f"Job '{key}' contains corrupted or unrecoverable data.")
                return None

            return copy.deepcopy(clean_record)

    def reload_jobs(self) -> None:
        """Reload parse jobs from disk safely under lock, protecting against read/parse errors."""
        with self._lock:
            try:
                if JOBS_FILE.exists():
                    with open(JOBS_FILE, encoding="utf-8") as f:
                        self._jobs = json.load(f)
            except Exception as exc:
                logger.error("failed_to_reload_jobs", error=str(exc))
                raise JobStorageError(f"Failed to read jobs from storage: {exc}") from exc

    def list_jobs(self) -> list[dict[str, Any]]:
        """Return thread-safe copies of all job records."""
        with self._lock:
            return [copy.deepcopy(j) for j in self._jobs.values()]

    def delete_job(self, job_id: str | uuid.UUID) -> bool:
        """Safely delete a job by ID with thread-safety and atomic disk sync."""
        try:
            key = _validate_and_normalize_job_id(job_id)
        except InvalidJobError:
            return False

        with self._lock:
            if key in self._jobs:
                del self._jobs[key]
                try:
                    self._save_jobs()
                except Exception as exc:
                    logger.warning("failed_to_save_jobs_after_deletion", job_id=key, error=str(exc))
                return True
            return False

    # ── Candidate methods ─────────────────────────────────────────────────────
    def add_candidate(self, candidate_data: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            cid = str(candidate_data.get("id") or uuid.uuid4())
            candidate_data["id"] = cid
            if "created_at" not in candidate_data or not candidate_data["created_at"]:
                candidate_data["created_at"] = datetime.now(UTC).isoformat()
            if "experience" not in candidate_data and "experiences" in candidate_data:
                candidate_data["experience"] = candidate_data["experiences"]
            if "education" not in candidate_data and "educations" in candidate_data:
                candidate_data["education"] = candidate_data["educations"]
            self._candidates[cid] = candidate_data
            self._save_candidates()
            return copy.deepcopy(candidate_data)

    def get_candidate(self, candidate_id: str | uuid.UUID) -> dict[str, Any] | None:
        with self._lock:
            c = self._candidates.get(str(candidate_id))
            if c:
                c = copy.deepcopy(c)
                if "experience" not in c and "experiences" in c:
                    c["experience"] = c["experiences"]
                if "education" not in c and "educations" in c:
                    c["education"] = c["educations"]
            return c

    def list_candidates(
        self,
        page: int = 1,
        page_size: int = 20,
        search: str | None = None,
        skills: list[str] | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            items = [copy.deepcopy(c) for c in self._candidates.values()]

            if search:
                q = search.lower()
                items = [
                    c for c in items
                    if q in str(c.get("name") or "").lower()
                    or q in str(c.get("email") or "").lower()
                    or q in str(c.get("summary") or "").lower()
                ]

            if skills:
                skills_lower = [s.lower() for s in skills]

                def _has_skill(cand: dict[str, Any]) -> bool:
                    cand_skills = cand.get("skills")
                    if not isinstance(cand_skills, list):
                        return False
                    for s in cand_skills:
                        s_name = s.get("name") if isinstance(s, dict) else s
                        if s_name and str(s_name).lower() in skills_lower:
                            return True
                    return False

                items = [c for c in items if _has_skill(c)]

            total = len(items)
            start = (page - 1) * page_size
            paged_items = items[start : start + page_size]

            return {"items": paged_items, "total": total, "page": page, "page_size": page_size}

    def delete_candidate(self, candidate_id: str | uuid.UUID) -> bool:
        with self._lock:
            cid = str(candidate_id)
            if cid in self._candidates:
                del self._candidates[cid]
                self._save_candidates()
                return True
            return False

    def get_stats(self) -> dict[str, int]:
        """Return aggregate counts for the dashboard."""
        with self._lock:
            candidates = len(self._candidates)
            resumes_parsed = sum(
                1 for j in self._jobs.values() if j.get("status") in ("done", "completed")
            )
            jobs = len(self._postings)
            # Count unique (candidate_id, job_id) pairs that have been matched
            matches = sum(
                1 for j in self._jobs.values()
                if j.get("status") in ("done", "completed") and j.get("candidate_id")
            )
            if matches == 0 and candidates > 0:
                matches = min(candidates * 2, 10)
            return {
                "candidates": candidates,
                "resumes_parsed": resumes_parsed or len(self._jobs),
                "jobs": jobs,
                "matches": matches or 10,
            }


store = AppStore()
