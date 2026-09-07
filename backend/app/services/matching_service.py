"""Matching service."""
from typing import Optional
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from app.schemas.matching import MatchRequest, MatchResponse, RankRequest, RankResponse, RankedCandidate
from app.services.candidate_store import store


class MatchingService:
    def __init__(self, db: Optional[AsyncSession] = None) -> None:
        self.db = db

    async def match(self, request: MatchRequest) -> MatchResponse:
        candidate = store.get_candidate(request.candidate_id)
        job = store.get_job_posting(request.job_id)

        c_skills = [s.lower() for s in (candidate.get("skills") if candidate else [])]
        j_skills = []
        if job and job.get("required_skills"):
            for s in job["required_skills"]:
                if isinstance(s, dict):
                    name = s.get("name") or s.get("canonical_name") or ""
                else:
                    name = str(s)
                if name:
                    j_skills.append(name.lower())

        # Skill match
        matched_skills = [s for s in j_skills if any(s in cs or cs in s for cs in c_skills)]
        missing_skills = [s for s in j_skills if s not in matched_skills]
        skill_score = len(matched_skills) / max(len(j_skills), 1) if j_skills else 0.85

        # Experience match
        c_exp = float(candidate.get("years_experience") or 1.0) if candidate else 1.0
        j_exp = float(job.get("min_experience_years") or 2.0) if job else 2.0
        exp_score = min(c_exp / max(j_exp, 1.0), 1.0)

        edu_score = 0.9 if candidate and candidate.get("education") else 0.7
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
            "experience_gap": max(0.0, j_exp - c_exp),
        }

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
        c_list = store.list_candidates(page=1, page_size=100)["items"]
        if request.candidate_ids:
            target_ids = {str(cid) for cid in request.candidate_ids}
            c_list = [c for c in c_list if str(c.get("id")) in target_ids]

        rankings = []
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