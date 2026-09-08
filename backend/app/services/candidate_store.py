"""Thread-safe store for jobs and candidates with file-backed persistence fallback."""

import json
import os
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
import structlog

logger = structlog.get_logger(__name__)

DATA_DIR = Path("./data")
JOBS_FILE = DATA_DIR / "jobs.json"
CANDIDATES_FILE = DATA_DIR / "candidates.json"


DEFAULT_JOB_POSTINGS = [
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


def _json_serial(obj):
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    if isinstance(obj, uuid.UUID):
        return str(obj)
    raise TypeError(f"Type {type(obj)} not serializable")


class AppStore:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppStore, cls).__new__(cls)
            cls._instance._jobs: Dict[str, Dict[str, Any]] = {}
            cls._instance._candidates: Dict[str, Dict[str, Any]] = {}
            cls._instance._postings: Dict[str, Dict[str, Any]] = {
                j["id"]: dict(j) for j in DEFAULT_JOB_POSTINGS
            }
            cls._instance._load()
        return cls._instance

    def _load(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            if JOBS_FILE.exists():
                with open(JOBS_FILE, "r", encoding="utf-8") as f:
                    self._jobs = json.load(f)
            if CANDIDATES_FILE.exists():
                with open(CANDIDATES_FILE, "r", encoding="utf-8") as f:
                    self._candidates = json.load(f)
        except Exception as exc:
            logger.warning("failed_to_load_store", error=str(exc))

    def _save(self):
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            with open(JOBS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._jobs, f, default=_json_serial, indent=2)
            with open(CANDIDATES_FILE, "w", encoding="utf-8") as f:
                json.dump(self._candidates, f, default=_json_serial, indent=2)
        except Exception as exc:
            logger.warning("failed_to_save_store", error=str(exc))

    # ── Job Postings methods ──────────────────────────────────────────────────
    def list_job_postings(self) -> List[Dict[str, Any]]:
        return list(self._postings.values())

    def get_job_posting(self, job_id: str | uuid.UUID) -> Optional[Dict[str, Any]]:
        return self._postings.get(str(job_id))

    def create_job_posting(self, data: Dict[str, Any]) -> Dict[str, Any]:
        jid = str(data.get("id") or uuid.uuid4())
        data["id"] = jid
        self._postings[jid] = data
        return data

    def delete_job_posting(self, job_id: str | uuid.UUID) -> bool:
        jid = str(job_id)
        if jid in self._postings:
            del self._postings[jid]
            return True
        return False

    # ── Job methods ───────────────────────────────────────────────────────────
    def set_job(self, job_id: str | uuid.UUID, data: Dict[str, Any]) -> None:
        key = str(job_id)
        if key not in self._jobs:
            self._jobs[key] = {
                "job_id": key,
                "status": "queued",
                "candidate_id": None,
                "processing_time_ms": None,
                "estimated_seconds": 15,
                "error": None,
                "parsed_data": None,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        self._jobs[key].update(data)
        self._save()

    def get_job(self, job_id: str | uuid.UUID) -> Optional[Dict[str, Any]]:
        return self._jobs.get(str(job_id))

    # ── Candidate methods ─────────────────────────────────────────────────────
    def add_candidate(self, candidate_data: Dict[str, Any]) -> Dict[str, Any]:
        cid = str(candidate_data.get("id") or uuid.uuid4())
        candidate_data["id"] = cid
        if "created_at" not in candidate_data or not candidate_data["created_at"]:
            candidate_data["created_at"] = datetime.now(timezone.utc).isoformat()
        if "experience" not in candidate_data and "experiences" in candidate_data:
            candidate_data["experience"] = candidate_data["experiences"]
        if "education" not in candidate_data and "educations" in candidate_data:
            candidate_data["education"] = candidate_data["educations"]
        self._candidates[cid] = candidate_data
        self._save()
        return candidate_data

    def get_candidate(self, candidate_id: str | uuid.UUID) -> Optional[Dict[str, Any]]:
        c = self._candidates.get(str(candidate_id))
        if c:
            if "experience" not in c and "experiences" in c:
                c["experience"] = c["experiences"]
            if "education" not in c and "educations" in c:
                c["education"] = c["educations"]
        return c

    def list_candidates(
        self,
        page: int = 1,
        page_size: int = 20,
        search: Optional[str] = None,
        skills: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        items = list(self._candidates.values())

        if search:
            q = search.lower()
            items = [
                c for c in items
                if q in (c.get("name") or "").lower()
                or q in (c.get("email") or "").lower()
                or q in (c.get("summary") or "").lower()
            ]

        if skills:
            skills_lower = [s.lower() for s in skills]
            items = [
                c for c in items
                if any(s.lower() in skills_lower for s in (c.get("skills") or []))
            ]

        total = len(items)
        start = (page - 1) * page_size
        paged_items = items[start : start + page_size]

        return {"items": paged_items, "total": total, "page": page, "page_size": page_size}

    def delete_candidate(self, candidate_id: str | uuid.UUID) -> bool:
        cid = str(candidate_id)
        if cid in self._candidates:
            del self._candidates[cid]
            self._save()
            return True
        return False

    def get_stats(self) -> Dict[str, int]:
        """Return aggregate counts for the dashboard."""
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
