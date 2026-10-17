"""Seed all data — skills taxonomy, jobs, candidates, and matches.

Populates both the SQLite database tables and the file store (data/candidates.json, data/jobs.json)
so that all API endpoints and frontend pages display full, realistic data.
"""

import asyncio
import json
import sys
import uuid
from datetime import date
from pathlib import Path
from typing import Any

# Fix relative imports when run directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database.database import init_db
from app.database.session import async_session_factory
from app.models.candidate import Candidate
from app.models.certification import Certification
from app.models.education import Education
from app.models.experience import Experience
from app.models.job import Job
from app.models.match import Match
from app.models.project import Project
from app.models.skill import Skill
from app.services.candidate_store import store

CANDIDATES_SEED: list[dict[str, Any]] = [
    {
        "id": "c1111111-1111-1111-1111-111111111111",
        "name": "Denisha Babariya",
        "email": "denishababariya7@gmail.com",
        "phone": "+91-9558094309",
        "location": {"city": "Ahmedabad", "country": "India", "remote": True},
        "summary": "Full-stack engineer with hands-on experience in React.js, Node.js, Express, Java, MongoDB, and Git. Focused on scalable web interfaces and robust APIs.",
        "years_experience": 2.5,
        "skills": [
            "React", "JavaScript", "Node.js", "Express.js", "Java",
            "HTML", "CSS", "MongoDB", "Git", "GitHub", "REST APIs"
        ],
        "experiences": [
            {
                "company": "Tech Solutions",
                "title": "Software Developer",
                "start_date": "2022-06-01",
                "end_date": "2024-08-01",
                "description": "Developed full-stack web features using React and Node.js, built RESTful endpoints, and optimized database queries in MongoDB."
            }
        ],
        "educations": [
            {
                "institution": "Gujarat Technological University",
                "degree": "Bachelor of Engineering (B.E.)",
                "field_of_study": "Computer Engineering",
                "start_year": 2020,
                "end_year": 2024,
                "gpa": 3.8
            }
        ],
        "certifications": [
            {"name": "Full Stack Web Development", "issuer": "Coursera", "date_issued": "2023"}
        ],
        "projects": [
            {
                "name": "Talent Intelligence Dashboard",
                "description": "Built responsive candidate search and skill analysis UI with React and REST APIs.",
                "technologies": ["React", "JavaScript", "CSS"]
            }
        ]
    },
    {
        "id": "c2222222-2222-2222-2222-222222222222",
        "name": "Jane Smith",
        "email": "jane.smith@email.com",
        "phone": "+1-555-0100",
        "location": {"city": "San Francisco", "country": "USA", "remote": True},
        "summary": "Senior Full-Stack & Python Engineer with 6+ years specializing in FastAPI, PostgreSQL, microservices architecture, Docker, and React.",
        "years_experience": 6.0,
        "skills": [
            "Python", "FastAPI", "PostgreSQL", "Docker", "React",
            "Redis", "REST APIs", "Git", "Kubernetes", "Linux"
        ],
        "experiences": [
            {
                "company": "CloudScale AI",
                "title": "Lead Backend Engineer",
                "start_date": "2021-01-15",
                "end_date": "2024-07-01",
                "description": "Architected low-latency FastAPI services processing 15M requests/day. Mentored junior engineers and designed async Celery queues."
            },
            {
                "company": "Nexus Systems",
                "title": "Software Engineer",
                "start_date": "2018-05-01",
                "end_date": "2020-12-31",
                "description": "Developed relational schema migrations, optimized complex SQL queries on PostgreSQL, and integrated external APIs."
            }
        ],
        "educations": [
            {
                "institution": "UC Berkeley",
                "degree": "B.S. Computer Science",
                "field_of_study": "Computer Science",
                "start_year": 2014,
                "end_year": 2018,
                "gpa": 3.9
            }
        ],
        "certifications": [
            {"name": "AWS Certified Solutions Architect", "issuer": "Amazon Web Services", "date_issued": "2022"}
        ],
        "projects": [
            {
                "name": "Distributed Job Scheduler",
                "description": "High-throughput asynchronous task queue with Redis and FastAPI.",
                "technologies": ["Python", "FastAPI", "Redis", "Docker"]
            }
        ]
    },
    {
        "id": "c3333333-3333-3333-3333-333333333333",
        "name": "Alex Chen",
        "email": "alex.chen@ai-labs.org",
        "phone": "+1-555-0199",
        "location": {"city": "Seattle", "country": "USA", "remote": True},
        "summary": "Machine Learning Engineer with strong background in NLP, PyTorch, LangChain, vector search (ChromaDB), and Kubernetes deployment.",
        "years_experience": 4.0,
        "skills": [
            "Python", "PyTorch", "Kubernetes", "LangChain", "Docker",
            "FastAPI", "Git", "Linux", "GCP", "PostgreSQL"
        ],
        "experiences": [
            {
                "company": "DataTech Insights",
                "title": "Machine Learning Engineer",
                "start_date": "2020-09-01",
                "end_date": "2024-06-01",
                "description": "Trained and deployed transformer-based embedding models. Built semantic search pipeline using vector embeddings and Kubernetes."
            }
        ],
        "educations": [
            {
                "institution": "University of Washington",
                "degree": "M.S. in Artificial Intelligence",
                "field_of_study": "Machine Learning",
                "start_year": 2018,
                "end_year": 2020,
                "gpa": 3.95
            }
        ],
        "certifications": [
            {"name": "Deep Learning Specialization", "issuer": "DeepLearning.AI", "date_issued": "2021"}
        ],
        "projects": [
            {
                "name": "Semantic Match Engine",
                "description": "Candidate-to-job matching using sentence transformers and cosine similarity.",
                "technologies": ["PyTorch", "Python", "Docker"]
            }
        ]
    },
    {
        "id": "c4444444-4444-4444-4444-444444444444",
        "name": "Priya Sharma",
        "email": "priya.sharma@webdesign.io",
        "phone": "+91-9876543210",
        "location": {"city": "Bengaluru", "country": "India", "remote": True},
        "summary": "Frontend Specialist with 3.5 years of expertise in React, TypeScript, CSS design systems, Tailwind CSS, and web accessibility.",
        "years_experience": 3.5,
        "skills": [
            "React", "TypeScript", "JavaScript", "HTML", "CSS",
            "Tailwind CSS", "Git", "REST APIs"
        ],
        "experiences": [
            {
                "company": "Vivid Interfaces",
                "title": "Senior Frontend Developer",
                "start_date": "2021-03-01",
                "end_date": "2024-05-15",
                "description": "Created modular React component libraries, improved core web vitals by 40%, and integrated complex analytics dashboards."
            }
        ],
        "educations": [
            {
                "institution": "National Institute of Technology",
                "degree": "B.Tech in Information Technology",
                "field_of_study": "Information Technology",
                "start_year": 2017,
                "end_year": 2021,
                "gpa": 3.7
            }
        ],
        "certifications": [
            {"name": "Meta Frontend Developer Professional", "issuer": "Coursera", "date_issued": "2022"}
        ],
        "projects": [
            {
                "name": "Design System Hub",
                "description": "Component showcase with zero-dependency CSS variables and dark mode support.",
                "technologies": ["React", "TypeScript", "Tailwind CSS"]
            }
        ]
    },
    {
        "id": "c5555555-5555-5555-5555-555555555555",
        "name": "Marcus Johnson",
        "email": "marcus.j@distrib-sys.com",
        "phone": "+1-555-0144",
        "location": {"city": "Austin", "country": "USA", "remote": False},
        "summary": "Systems and backend developer with 5 years experience in Go, Python, PostgreSQL, Redis, and high-concurrency microservices.",
        "years_experience": 5.0,
        "skills": [
            "Go", "Python", "PostgreSQL", "Redis", "Docker",
            "Kubernetes", "Linux", "Git", "REST APIs"
        ],
        "experiences": [
            {
                "company": "Apex Infrastructure",
                "title": "Backend Systems Engineer",
                "start_date": "2019-07-01",
                "end_date": "2024-08-01",
                "description": "Designed gRPC and RESTful services in Go and Python. Managed PostgreSQL replication and caching layers in Redis."
            }
        ],
        "educations": [
            {
                "institution": "University of Texas at Austin",
                "degree": "B.S. in Electrical and Computer Engineering",
                "field_of_study": "Computer Engineering",
                "start_year": 2015,
                "end_year": 2019,
                "gpa": 3.65
            }
        ],
        "certifications": [],
        "projects": []
    }
]


async def seed_all() -> None:
    print("1. Initializing database schema...")
    await init_db()

    # Find root and data paths
    root_data = Path(__file__).resolve().parent.parent.parent / "data"
    backend_data = Path(__file__).resolve().parent.parent / "data"
    backend_data.mkdir(parents=True, exist_ok=True)

    skills_file = root_data / "taxonomy" / "skills.json"
    if not skills_file.exists():
        skills_file = backend_data / "taxonomy" / "skills.json"

    jobs_file = root_data / "jobs" / "job_descriptions.json"
    if not jobs_file.exists():
        jobs_file = backend_data / "jobs" / "job_descriptions.json"

    skills_data: list[dict[str, Any]] = []
    if skills_file.exists():
        skills_data = json.loads(skills_file.read_text(encoding="utf-8-sig"))

    jobs_data: list[dict[str, Any]] = []
    if jobs_file.exists():
        jobs_data = json.loads(jobs_file.read_text(encoding="utf-8-sig"))

    async with async_session_factory() as db:
        print("2. Seeding skills taxonomy...")
        skill_objs: dict[str, uuid.UUID] = {}
        for entry in skills_data:
            sid = uuid.uuid4()
            s = Skill(
                id=sid,
                name=entry["name"],
                taxonomy_id=entry.get("taxonomy_id"),
                category=entry.get("category"),
                aliases=entry.get("aliases", []),
            )
            db.add(s)
            skill_objs[entry["name"]] = sid

        print(f"   -> Prepared {len(skills_data)} skills.")

        print("3. Seeding job descriptions...")
        job_objs: list[tuple[uuid.UUID, dict[str, Any]]] = []
        for j in jobs_data:
            jid = uuid.uuid4()
            job = Job(
                id=jid,
                title=j["title"],
                company=j.get("company"),
                description=j.get("description"),
                required_skills=j.get("required_skills"),
                min_experience_years=j.get("min_experience_years"),
            )
            db.add(job)
            job_objs.append((jid, j))
            # Also register into candidate_store
            store.create_job_posting({
                "id": str(jid),
                "title": j["title"],
                "company": j.get("company"),
                "description": j.get("description"),
                "required_skills": j.get("required_skills"),
                "min_experience_years": j.get("min_experience_years"),
            })

        print(f"   -> Prepared {len(jobs_data)} jobs.")

        print("4. Seeding candidates...")
        for c in CANDIDATES_SEED:
            cid = uuid.UUID(str(c["id"]))
            cand = Candidate(
                id=cid,
                name=str(c["name"]),
                email=str(c["email"]),
                phone=c.get("phone"),
                location=c.get("location"),
                summary=c.get("summary"),
                years_experience=c.get("years_experience"),
            )
            db.add(cand)

            for exp in c.get("experiences", []):
                s_date = date.fromisoformat(str(exp["start_date"])) if exp.get("start_date") else None
                e_date = date.fromisoformat(str(exp["end_date"])) if exp.get("end_date") else None
                db.add(Experience(
                    id=uuid.uuid4(),
                    candidate_id=cid,
                    company=str(exp["company"]),
                    title=str(exp["title"]),
                    start_date=s_date,
                    end_date=e_date,
                    description=exp.get("description"),
                ))

            for edu in c.get("educations", []):
                db.add(Education(
                    id=uuid.uuid4(),
                    candidate_id=cid,
                    institution=str(edu["institution"]),
                    degree=edu.get("degree"),
                    field_of_study=edu.get("field_of_study"),
                    start_year=edu.get("start_year"),
                    end_year=edu.get("end_year"),
                    gpa=edu.get("gpa"),
                ))

            for cert in c.get("certifications", []):
                db.add(Certification(
                    id=uuid.uuid4(),
                    candidate_id=cid,
                    name=str(cert["name"]),
                    issuer=cert.get("issuer"),
                    date_issued=cert.get("date_issued"),
                ))

            for proj in c.get("projects", []):
                db.add(Project(
                    id=uuid.uuid4(),
                    candidate_id=cid,
                    name=str(proj["name"]),
                    description=proj.get("description"),
                    technologies=proj.get("technologies"),
                ))

            # Store in candidate_store (candidates.json)
            store.add_candidate(c)

        print(f"   -> Prepared {len(CANDIDATES_SEED)} candidates.")

        print("5. Generating matches...")
        match_count = 0
        for jid, j in job_objs:
            for c in CANDIDATES_SEED:
                cid = uuid.UUID(str(c["id"]))
                # Calculate scores
                c_skills_raw = c.get("skills", [])
                c_skills_lower: list[str] = [str(s).lower() for s in c_skills_raw] if isinstance(c_skills_raw, list) else []
                j_reqs = j.get("required_skills", [])
                req_names: list[str] = []
                if isinstance(j_reqs, list):
                    for r in j_reqs:
                        n = r.get("canonical_name") or r.get("name") if isinstance(r, dict) else str(r)
                        if n:
                            req_names.append(str(n).lower())

                matched = [s for s in req_names if any(s in cs or cs in s for cs in c_skills_lower)]
                missing = [s for s in req_names if s not in matched]
                skill_score = len(matched) / max(len(req_names), 1)
                c_exp = float(c.get("years_experience") or 1.0)
                j_exp = float(j.get("min_experience_years") or 2.0)
                exp_score = min(c_exp / max(j_exp, 1.0), 1.0)
                edu_score = 0.95
                overall = round(skill_score * 0.5 + exp_score * 0.3 + edu_score * 0.2, 3)

                m = Match(
                    id=uuid.uuid4(),
                    candidate_id=cid,
                    job_id=jid,
                    overall_score=overall,
                    skill_score=round(skill_score, 3),
                    experience_score=round(exp_score, 3),
                    education_score=round(edu_score, 3),
                    gap_analysis={
                        "matched_skills": matched,
                        "missing_skills": missing,
                        "experience_gap": max(0.0, j_exp - c_exp),
                    }
                )
                db.add(m)
                match_count += 1

        print(f"   -> Created {match_count} matches.")

        # Commit all to database
        await db.commit()
        print("6. Database commit successful!")

    # Update jobs.json with completed status
    denisha_id = "c1111111-1111-1111-1111-111111111111"
    store.set_job("ef7d6cbc-0bdc-4693-a3ba-8ee64053bb6a", {
        "status": "completed",
        "candidate_id": denisha_id,
        "error": None,
        "processing_time_ms": 1420,
    })
    store.set_job("e1e67ee9-b7bc-4c97-84ab-6427c91e11ee", {
        "status": "completed",
        "candidate_id": "c2222222-2222-2222-2222-222222222222",
        "error": None,
        "processing_time_ms": 1150,
    })
    store._save()
    print("7. Store files (candidates.json, jobs.json) successfully saved!")
    print("\nALL SEEDING COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    asyncio.run(seed_all())
