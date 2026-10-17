"""Matching service."""
import uuid
from typing import Any

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import Match
from app.schemas.matching import (
    MatchRequest,
    MatchResponse,
    RankedCandidate,
    RankRequest,
    RankResponse,
)
from app.services.candidate_store import store


class MatchingService:
    def __init__(self, db: AsyncSession | None = None) -> None:
        self.db = db

    async def match(self, request: MatchRequest) -> MatchResponse:
        candidate: dict[str, Any] | None = None
        job: dict[str, Any] | None = None

        if self.db is not None:
            try:
                cand_res = await self.db.execute(select(Candidate).where(Candidate.id == request.candidate_id))
                db_cand = cand_res.scalar_one_or_none()
                if db_cand:
                    candidate = {
                        "id": str(db_cand.id),
                        "name": db_cand.name,
                        "email": db_cand.email,
                        "years_experience": float(db_cand.years_experience) if db_cand.years_experience is not None else 1.0,
                        "skills": getattr(db_cand, "skills", None) or [],
                        "education": getattr(db_cand, "education", None) or [],
                    }
                job_res = await self.db.execute(select(Job).where(Job.id == request.job_id))
                db_job = job_res.scalar_one_or_none()
                if db_job:
                    raw_req = db_job.required_skills
                    required_skills: list[Any] = [raw_req] if isinstance(raw_req, dict) else (list(raw_req) if raw_req else [])
                    job = {
                        "id": str(db_job.id),
                        "title": db_job.title,
                        "company": db_job.company,
                        "required_skills": required_skills,
                        "min_experience_years": float(db_job.min_experience_years or 2.0),
                    }
            except Exception:
                pass

        if not candidate:
            candidate = store.get_candidate(request.candidate_id)
        if not job:
            job = store.get_job_posting(request.job_id)

        if not candidate:
            raise HTTPException(status_code=404, detail="Candidate not found.")
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")

        # Candidate raw skills
        raw_c_skills_val = candidate.get("skills") if candidate else None
        raw_c_skills: list[Any] = raw_c_skills_val if isinstance(raw_c_skills_val, list) else []
        c_skills_clean: list[str] = []
        for s in raw_c_skills:
            if isinstance(s, dict):
                c_skills_clean.append(str(s.get("name") or s.get("canonical_name") or ""))
            elif isinstance(s, str):
                c_skills_clean.append(s)

        c_skills = [s.lower() for s in c_skills_clean if s]
        j_skills: list[str] = []
        j_skills_display: dict[str, str] = {}
        job_req_val = job.get("required_skills") if job else None
        job_req_skills: list[Any] = job_req_val if isinstance(job_req_val, list) else []
        for s in job_req_skills:
            if isinstance(s, dict):
                name = str(s.get("name") or s.get("canonical_name") or "")
            else:
                name = str(s)
            if name:
                low = name.lower()
                j_skills.append(low)
                j_skills_display[low] = name

        # Skill match
        matched_skills: list[str] = []
        for js in j_skills:
            if any(js in cs or cs in js for cs in c_skills):
                matched_skills.append(j_skills_display.get(js, js.title()))

        missing_skills: list[str] = [
            j_skills_display.get(js, js.title())
            for js in j_skills
            if j_skills_display.get(js, js.title()) not in matched_skills
        ]

        # Additional candidate skills that aren't strictly required
        additional_skills: list[str] = []
        for cs_name in c_skills_clean:
            cs_low = cs_name.lower()
            if not any(cs_low in js or js in cs_low for js in j_skills):
                additional_skills.append(cs_name)

        skill_score = len(matched_skills) / max(len(j_skills), 1) if j_skills else 0.85

        # Experience match
        c_exp = float(str(candidate.get("years_experience", 1.0))) if candidate and candidate.get("years_experience") is not None else 1.0
        j_exp = float(str(job.get("min_experience_years", 2.0))) if job and job.get("min_experience_years") is not None else 2.0
        exp_score = min(c_exp / max(j_exp, 1.0), 1.0)

        edu_raw = candidate.get("education") if candidate else None
        edu_list: list[Any] = edu_raw if isinstance(edu_raw, list) else []
        edu_score = 0.95 if edu_list else 0.70
        semantic_score = (skill_score * 0.7) + (exp_score * 0.3)

        w = request.weights
        w_skills = w.skills if w else 0.50
        w_exp = w.experience if w else 0.25
        w_edu = w.education if w else 0.10
        w_sem = w.semantic if w else 0.15

        overall = (skill_score * w_skills) + (exp_score * w_exp) + (edu_score * w_edu) + (semantic_score * w_sem)

        gap_analysis = {
            "missing_skills": missing_skills,
            "matched_skills": matched_skills,
            "additional_skills": additional_skills[:8],
            "candidate_exp": c_exp,
            "required_exp": j_exp,
            "experience_gap": max(0.0, round(j_exp - c_exp, 1)),
            "education": edu_list,
        }

        if self.db is not None:
            try:
                db_match = Match(
                    candidate_id=request.candidate_id,
                    job_id=request.job_id,
                    overall_score=round(overall, 4),
                    skill_score=round(skill_score, 4),
                    experience_score=round(exp_score, 4),
                    education_score=round(edu_score, 4),
                    gap_analysis=gap_analysis,
                )
                self.db.add(db_match)
                await self.db.flush()
            except Exception:
                pass

        return MatchResponse(
            candidate_id=request.candidate_id,
            job_id=request.job_id,
            overall_score=round(overall, 3),
            skill_score=round(skill_score, 3),
            experience_score=round(exp_score, 3),
            education_score=round(edu_score, 3),
            semantic_score=round(semantic_score, 3),
            gap_analysis=gap_analysis,
        )

    async def rank(self, request: RankRequest) -> RankResponse:
        job = None
        if self.db is not None:
            try:
                job_res = await self.db.execute(select(Job).where(Job.id == request.job_id))
                db_job = job_res.scalar_one_or_none()
                if db_job:
                    job = db_job
            except Exception:
                pass
        if not job:
            job = store.get_job_posting(request.job_id)
        if not job:
            raise HTTPException(status_code=404, detail="Job not found.")

        c_list = store.list_candidates(page=1, page_size=100)["items"]
        if request.candidate_ids:
            target_ids = {str(cid) for cid in request.candidate_ids}
            c_list = [c for c in c_list if str(c.get("id")) in target_ids]

        rankings: list[tuple[uuid.UUID, float]] = []
        for c in c_list:
            cid = uuid.UUID(str(c["id"]))
            res = await self.match(MatchRequest(candidate_id=cid, job_id=request.job_id, weights=request.weights))
            rankings.append((cid, res.overall_score))

        rankings.sort(key=lambda x: x[1], reverse=True)
        ranked_candidates = [
            RankedCandidate(candidate_id=cid, rank=idx + 1, overall_score=score)
            for idx, (cid, score) in enumerate(rankings[:request.top_k])
        ]

        return RankResponse(job_id=request.job_id, rankings=ranked_candidates)