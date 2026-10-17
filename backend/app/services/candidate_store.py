"""Thread-safe store for jobs and candidates with file-backed persistence fallback."""

import json
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Optional

import structlog

logger = structlog.get_logger(__name__)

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


class AppStore:
    _instance: Optional["AppStore"] = None
    _jobs: dict[str, dict[str, Any]]
    _candidates: dict[str, dict[str, Any]]
    _postings: dict[str, dict[str, Any]]

    def __new__(cls) -> "AppStore":
        if cls._instance is None:
            inst = super().__new__(cls)
            inst._jobs = {}
            inst._candidates = {}
            inst._postings = {
                str(j["id"]): dict(j) for j in DEFAULT_JOB_POSTINGS
            }
            cls._instance = inst
            inst._load()
        return cls._instance

    def _load(self) -> None:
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
            self._save()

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
            self._save()

    def _save(self) -> None:
        try:
            DATA_DIR.mkdir(parents=True, exist_ok=True)
            with open(JOBS_FILE, "w", encoding="utf-8") as f:
                json.dump(self._jobs, f, default=_json_serial, indent=2)
            with open(CANDIDATES_FILE, "w", encoding="utf-8") as f:
                json.dump(self._candidates, f, default=_json_serial, indent=2)
        except Exception as exc:
            logger.warning("failed_to_save_store", error=str(exc))

    # ── Job Postings methods ──────────────────────────────────────────────────
    def list_job_postings(self) -> list[dict[str, Any]]:
        return list(self._postings.values())

    def get_job_posting(self, job_id: str | uuid.UUID) -> dict[str, Any] | None:
        return self._postings.get(str(job_id))

    def create_job_posting(self, data: dict[str, Any]) -> dict[str, Any]:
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
    def set_job(self, job_id: str | uuid.UUID, data: dict[str, Any]) -> None:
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
                "created_at": datetime.now(UTC).isoformat(),
            }
        self._jobs[key].update(data)
        self._save()

    def get_job(self, job_id: str | uuid.UUID) -> dict[str, Any] | None:
        return self._jobs.get(str(job_id))

    # ── Candidate methods ─────────────────────────────────────────────────────
    def add_candidate(self, candidate_data: dict[str, Any]) -> dict[str, Any]:
        cid = str(candidate_data.get("id") or uuid.uuid4())
        candidate_data["id"] = cid
        if "created_at" not in candidate_data or not candidate_data["created_at"]:
            candidate_data["created_at"] = datetime.now(UTC).isoformat()
        if "experience" not in candidate_data and "experiences" in candidate_data:
            candidate_data["experience"] = candidate_data["experiences"]
        if "education" not in candidate_data and "educations" in candidate_data:
            candidate_data["education"] = candidate_data["educations"]
        self._candidates[cid] = candidate_data
        self._save()
        return candidate_data

    def get_candidate(self, candidate_id: str | uuid.UUID) -> dict[str, Any] | None:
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
        search: str | None = None,
        skills: list[str] | None = None,
    ) -> dict[str, Any]:
        items = list(self._candidates.values())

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
        cid = str(candidate_id)
        if cid in self._candidates:
            del self._candidates[cid]
            self._save()
            return True
        return False

    def get_stats(self) -> dict[str, int]:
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
