"""Matching service."""
import math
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

# ---------------------------------------------------------------------------
# Skill-matching helpers
# ---------------------------------------------------------------------------

# Canonical alias map: every key is a lowercased alias; the value is the
# canonical lowercased form used for comparison.  Add new aliases here to
# keep the mapping in one maintainable place.
SKILL_ALIASES: dict[str, str] = {
    # JavaScript / TypeScript
    "js": "javascript",
    "ts": "typescript",
    # Node.js variants
    "nodejs": "node.js",
    "node js": "node.js",
    # React variants
    "reactjs": "react",
    "react js": "react",
    # Python variants
    "py": "python",
    # Kubernetes variants
    "k8s": "kubernetes",
    # PostgreSQL variants
    "postgres": "postgresql",
    # Machine Learning variants
    "ml": "machine learning",
    "ai": "artificial intelligence",
    # REST API variants
    "rest api": "rest apis",
    "rest": "rest apis",
}


def _normalize_skill(raw: str) -> str:
    """Return the canonical, lowercase, whitespace-normalized form of a skill name.

    Steps applied in order:
    1. Strip leading/trailing whitespace.
    2. Collapse internal runs of whitespace to a single space.
    3. Lowercase.
    4. Resolve via SKILL_ALIASES (so 'JS' -> 'javascript', 'NodeJS' -> 'node.js').
    """
    normalized = " ".join(raw.strip().split()).lower()
    return SKILL_ALIASES.get(normalized, normalized)


def _extract_skill_name(skill: Any) -> str:
    """Safely extract a skill name string from a str, dict, or unknown type.

    Returns an empty string for None, empty strings, unsupported types, and
    malformed dicts (missing both 'name' and 'canonical_name').
    """
    if skill is None:
        return ""
    if isinstance(skill, str):
        return skill
    if isinstance(skill, dict):
        # Prefer 'name', fall back to 'canonical_name'
        name = skill.get("name") or skill.get("canonical_name")
        return str(name) if name is not None else ""
    # Unsupported type (int, list, …) — ignore silently
    return ""


# ---------------------------------------------------------------------------
# Numeric-safety helpers
# ---------------------------------------------------------------------------

def _parse_experience(value: Any) -> "float | None":
    """Convert *value* to a non-negative finite float, or return None.

    Policy:
    - None / missing key  -> None  (caller treats as "unknown")
    - bool is rejected             (Python bool is int subclass; True==1
                                    would be silently valid otherwise)
    - Negative numbers    -> None  (negative experience is nonsensical)
    - NaN / Infinity      -> None  (non-finite is not a valid year count)
    - Numeric string      -> converted only if the *entire* string is a
                             valid finite non-negative number ("3abc" is
                             rejected, not silently converted to 3.0)

    Callers must handle None explicitly; do not silently substitute a default.
    """
    if value is None:
        return None
    # bool subclasses int; reject explicitly to avoid True -> 1.0 surprise
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        if not math.isfinite(f) or f < 0:
            return None
        return f
    if isinstance(value, str):
        stripped = value.strip()
        if not stripped:
            return None
        try:
            f = float(stripped)
        except ValueError:
            return None
        if not math.isfinite(f) or f < 0:
            return None
        return f
    # Any other type (list, dict, ...) is invalid
    return None


def _validate_weights(w_skills: float, w_exp: float, w_edu: float, w_sem: float) -> None:
    """Raise ValueError for any weight that is non-finite, negative, or NaN.

    All four weights must be non-negative finite numbers.  They need not sum
    to 1.0; _normalize_weights() handles that automatically.
    """
    for name, val in (
        ("skills", w_skills),
        ("experience", w_exp),
        ("education", w_edu),
        ("semantic", w_sem),
    ):
        if not isinstance(val, (int, float)) or isinstance(val, bool):
            raise ValueError(
                f"Weight '{name}' must be a number, got {type(val).__name__!r}."
            )
        if not math.isfinite(val):
            raise ValueError(f"Weight '{name}' must be finite, got {val!r}.")
        if val < 0:
            raise ValueError(f"Weight '{name}' must be non-negative, got {val!r}.")


def _normalize_weights(
    w_skills: float, w_exp: float, w_edu: float, w_sem: float
) -> "tuple[float, float, float, float]":
    """Return weights normalized so they sum exactly to 1.0.

    Policy: callers are NOT required to pre-normalize.  Automatic
    normalization is documented behavior -- it guarantees overall_score
    remains in [0.0, 1.0] regardless of input weight magnitudes.
    Weights (1, 1, 1, 1) produce an identical result to (0.25, 0.25, 0.25, 0.25).

    If all weights are 0.0, fall back to equal weights (0.25 each) rather
    than raising a division-by-zero error.
    """
    total = w_skills + w_exp + w_edu + w_sem
    if total <= 0.0:
        return 0.25, 0.25, 0.25, 0.25
    return (
        w_skills / total,
        w_exp / total,
        w_edu / total,
        w_sem / total,
    )


def _education_score(edu_list: list, job: dict) -> float:
    """Compute a transparent education score in [0.0, 1.0].

    Policy (in order of precedence):
    1. If the job specifies a required education level (``required_education``
       key), full structural matching would be applied here.  That field is
       not yet stored on job postings, so we fall through to rule 2.
    2. If the job has *no* stated education requirement:
       - Candidate has at least one education entry -> 0.6
         (present; mild positive signal, but cannot claim a full match
          against an unknown requirement).
       - Candidate has no education data at all    -> 0.5
         (neutral; absence of data is not a penalty, no positive signal).

    The score is intentionally moderate -- it will never reach 0.95 merely
    because education data exists -- to prevent records from unfairly
    inflating the overall score when no job requirement is available.

    When a ``required_education`` field is added to the job schema this
    function should be extended to compare degree levels explicitly.
    """
    # Future hook: structured requirement matching
    # required_edu = job.get("required_education")
    # if required_edu: ...  (degree-level comparison goes here)

    return 0.6 if edu_list else 0.5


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
                        # Preserve None so _parse_experience() can treat it as "unknown"
                        "years_experience": db_cand.years_experience,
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
                        # Preserve None to distinguish "no requirement" from 0
                        "min_experience_years": db_job.min_experience_years,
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

        # ── Candidate skills ────────────────────────────────────────────────
        raw_c_skills_val = candidate.get("skills") if candidate else None
        raw_c_skills: list[Any] = raw_c_skills_val if isinstance(raw_c_skills_val, list) else []

        # (display_name, normalized_key) pairs; skip empty extractions
        c_pairs: list[tuple[str, str]] = []
        seen_c: set[str] = set()
        for s in raw_c_skills:
            display = _extract_skill_name(s)
            if not display.strip():
                continue
            key = _normalize_skill(display)
            if key not in seen_c:          # deduplicate after normalization
                seen_c.add(key)
                c_pairs.append((display, key))

        c_skill_keys: set[str] = {key for _, key in c_pairs}

        # ── Required (job) skills ───────────────────────────────────────────
        job_req_val = job.get("required_skills") if job else None
        job_req_skills: list[Any] = job_req_val if isinstance(job_req_val, list) else []

        # ordered list of (display_name, normalized_key); dedup by key
        j_pairs: list[tuple[str, str]] = []
        seen_j: set[str] = set()
        for s in job_req_skills:
            display = _extract_skill_name(s)
            if not display.strip():
                continue
            key = _normalize_skill(display)
            if key not in seen_j:
                seen_j.add(key)
                j_pairs.append((display, key))

        # ── Exact skill matching (no substring matching) ────────────────────
        matched_skills: list[str] = []
        missing_skills: list[str] = []
        for display, key in j_pairs:
            if key in c_skill_keys:
                matched_skills.append(display)   # each required skill matched once
            else:
                missing_skills.append(display)

        # ── Additional candidate skills not covered by requirements ─────────
        j_key_set: set[str] = {key for _, key in j_pairs}
        additional_skills: list[str] = [
            disp for disp, key in c_pairs if key not in j_key_set
        ]

        # ── Skill score ─────────────────────────────────────────────────────
        # Denominator = unique normalized required skills.
        # Policy: if there are no valid required skills the candidate cannot be
        # penalised, so the skill score is 1.0 (full marks by default).
        if j_pairs:
            skill_score = len(matched_skills) / len(j_pairs)
        else:
            skill_score = 1.0  # no requirements -> full marks by policy

        # ── Experience score ────────────────────────────────────────────────
        # _parse_experience() returns None for missing, invalid, negative, NaN,
        # or infinite values -- it never silently substitutes a default.
        #
        # Score rules:
        #   - No job requirement (j_exp_raw is None)         -> 1.0
        #     (no bar to clear; requirement waived).
        #   - j_exp == 0.0 explicitly                        -> 1.0
        #     (zero required experience; all candidates pass).
        #   - Requirement set, candidate data unknown/invalid -> 0.0
        #     (cannot confirm bar is met; conservative zero).
        #   - Both known                                     -> min(c/j, 1.0)
        c_exp_raw: "float | None" = _parse_experience(candidate.get("years_experience"))
        j_exp_raw: "float | None" = _parse_experience(job.get("min_experience_years"))

        if j_exp_raw is None:
            exp_score = 1.0
            c_exp: float = c_exp_raw if c_exp_raw is not None else 0.0
            j_exp: float = 0.0
        elif j_exp_raw == 0.0:
            exp_score = 1.0
            c_exp = c_exp_raw if c_exp_raw is not None else 0.0
            j_exp = 0.0
        elif c_exp_raw is None:
            exp_score = 0.0
            c_exp = 0.0
            j_exp = j_exp_raw
        else:
            exp_score = min(c_exp_raw / j_exp_raw, 1.0)
            c_exp = c_exp_raw
            j_exp = j_exp_raw

        # ── Education score ─────────────────────────────────────────────────
        # See _education_score() for the full policy rationale.
        edu_raw = candidate.get("education") if candidate else None
        edu_list: list[Any] = edu_raw if isinstance(edu_raw, list) else []
        edu_score = _education_score(edu_list, job)

        # ── Semantic score ──────────────────────────────────────────────────
        # Heuristic blend of skill + experience -- NOT an AI/ML embedding model.
        # 70/30 weighting: skill alignment is a stronger fit proxy than years alone.
        # Change only with documented justification.
        semantic_score = (skill_score * 0.7) + (exp_score * 0.3)

        # ── Weights & overall score ─────────────────────────────────────────
        w = request.weights
        w_skills = w.skills if w else 0.50
        w_exp = w.experience if w else 0.25
        w_edu = w.education if w else 0.10
        w_sem = w.semantic if w else 0.15

        # Reject NaN, Infinity, and negative weights (raises ValueError -> 422).
        _validate_weights(w_skills, w_exp, w_edu, w_sem)

        # Normalize so weights sum to 1.0 (documented automatic behavior;
        # callers are NOT required to pre-normalize).
        w_skills, w_exp, w_edu, w_sem = _normalize_weights(w_skills, w_exp, w_edu, w_sem)

        overall = (
            (skill_score * w_skills)
            + (exp_score * w_exp)
            + (edu_score * w_edu)
            + (semantic_score * w_sem)
        )
        # Clamp to [0.0, 1.0] to guard against residual floating-point drift.
        overall = max(0.0, min(1.0, overall))

        # ── Gap analysis ────────────────────────────────────────────────────
        # Store at full float precision; round only when writing to DB / API.
        experience_gap = max(0.0, j_exp - c_exp)

        gap_analysis = {
            "missing_skills": missing_skills,
            "matched_skills": matched_skills,
            "additional_skills": additional_skills[:8],
            "candidate_exp": c_exp,
            "required_exp": j_exp,
            "experience_gap": experience_gap,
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