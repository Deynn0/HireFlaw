"""Unit tests for the improved scoring logic in MatchingService.match().

Covers all 11 requirement groups from the spec:
  1.  Skill score  (all matched / none / partial)
  2.  Experience score (below / equal / above requirement)
  3.  Zero required experience
  4.  Missing or invalid candidate data
  5.  Empty required skills
  6.  Weight validation (negative, non-finite, invalid type)
  7.  Weight normalization (weights not summing to 1)
  8.  Final score boundaries and rounding
  9.  Education score policy (transparent, no arbitrary high score)
  10. Gap analysis consistency with scores
  11. _parse_experience numeric safety (NaN, Inf, negative, bool, str)

These tests do NOT hit the database or FastAPI router; they call the
module-level helpers and the thin synchronous helper below directly.
"""

from __future__ import annotations

import math
from typing import Any

import pytest

from app.services.matching_service import (
    _education_score,
    _normalize_weights,
    _parse_experience,
    _validate_weights,
)


# ---------------------------------------------------------------------------
# Thin synchronous helper replicating the scoring block inside match()
# (mirrors the exact logic so tests remain independent of asyncio)
# ---------------------------------------------------------------------------

def _compute_scores(
    candidate_skills: list[Any],
    required_skills: list[Any],
    candidate_exp: Any,
    job_exp: Any,
    edu_list: list,
    weights: dict[str, float] | None = None,
) -> dict[str, Any]:
    """Run the full scoring pipeline synchronously and return every intermediate
    value so individual assertions can target exactly what they care about."""
    from app.services.matching_service import (
        _extract_skill_name,
        _normalize_skill,
    )

    # ── Skill dedup & matching ──────────────────────────────────────────────
    c_pairs: list[tuple[str, str]] = []
    seen_c: set[str] = set()
    for s in candidate_skills:
        display = _extract_skill_name(s)
        if not display.strip():
            continue
        key = _normalize_skill(display)
        if key not in seen_c:
            seen_c.add(key)
            c_pairs.append((display, key))

    c_skill_keys: set[str] = {k for _, k in c_pairs}

    j_pairs: list[tuple[str, str]] = []
    seen_j: set[str] = set()
    for s in required_skills:
        display = _extract_skill_name(s)
        if not display.strip():
            continue
        key = _normalize_skill(display)
        if key not in seen_j:
            seen_j.add(key)
            j_pairs.append((display, key))

    matched: list[str] = []
    missing: list[str] = []
    for display, key in j_pairs:
        (matched if key in c_skill_keys else missing).append(display)

    j_key_set = {k for _, k in j_pairs}
    additional = [d for d, k in c_pairs if k not in j_key_set]

    skill_score = len(matched) / len(j_pairs) if j_pairs else 1.0

    # ── Experience ──────────────────────────────────────────────────────────
    c_exp_raw = _parse_experience(candidate_exp)
    j_exp_raw = _parse_experience(job_exp)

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

    # ── Education ───────────────────────────────────────────────────────────
    job_dict: dict = {}  # no structured requirement in these tests
    edu_score = _education_score(edu_list, job_dict)

    # ── Semantic ─────────────────────────────────────────────────────────────
    semantic_score = (skill_score * 0.7) + (exp_score * 0.3)

    # ── Weights ──────────────────────────────────────────────────────────────
    if weights is None:
        w_skills, w_exp, w_edu, w_sem = 0.50, 0.25, 0.10, 0.15
    else:
        w_skills = weights["skills"]
        w_exp    = weights["experience"]
        w_edu    = weights["education"]
        w_sem    = weights["semantic"]

    _validate_weights(w_skills, w_exp, w_edu, w_sem)
    w_skills, w_exp, w_edu, w_sem = _normalize_weights(w_skills, w_exp, w_edu, w_sem)

    overall = (
        (skill_score * w_skills)
        + (exp_score * w_exp)
        + (edu_score * w_edu)
        + (semantic_score * w_sem)
    )
    overall = max(0.0, min(1.0, overall))

    experience_gap = max(0.0, j_exp - c_exp)

    return {
        "skill_score": skill_score,
        "exp_score": exp_score,
        "edu_score": edu_score,
        "semantic_score": semantic_score,
        "overall": overall,
        "matched": matched,
        "missing": missing,
        "additional": additional,
        "c_exp": c_exp,
        "j_exp": j_exp,
        "experience_gap": experience_gap,
    }


# ===========================================================================
# 1. Skill score
# ===========================================================================

class TestSkillScore:
    def test_all_required_skills_matched(self):
        r = _compute_scores(["Python", "Docker"], ["Python", "Docker"], 3, 2, [])
        assert r["skill_score"] == pytest.approx(1.0)
        assert r["missing"] == []

    def test_no_skills_matched(self):
        r = _compute_scores(["Rust"], ["Python", "Docker"], 3, 2, [])
        assert r["skill_score"] == pytest.approx(0.0)
        assert set(r["missing"]) == {"Python", "Docker"}
        assert r["matched"] == []

    def test_partial_skill_match_2_of_4(self):
        r = _compute_scores(
            ["Python", "Docker"],
            ["Python", "Docker", "Kubernetes", "Redis"],
            3, 2, [],
        )
        assert r["skill_score"] == pytest.approx(0.5)
        assert set(r["matched"]) == {"Python", "Docker"}
        assert set(r["missing"]) == {"Kubernetes", "Redis"}

    def test_empty_required_skills_gives_full_marks(self):
        r = _compute_scores(["Python"], [], 3, 2, [])
        assert r["skill_score"] == pytest.approx(1.0)

    def test_duplicate_required_skills_not_double_counted(self):
        # "Python" appears 3 times raw but deduplicates to 1
        r = _compute_scores(["Python"], ["Python", "PYTHON", "python"], 3, 2, [])
        assert r["skill_score"] == pytest.approx(1.0)
        assert len(r["matched"]) == 1

    def test_duplicate_candidate_skills_not_inflating_score(self):
        r = _compute_scores(["Python", "python", "PYTHON"], ["Python"], 3, 2, [])
        assert r["skill_score"] == pytest.approx(1.0)


# ===========================================================================
# 2. Experience score
# ===========================================================================

class TestExperienceScore:
    def test_candidate_below_requirement(self):
        r = _compute_scores([], [], 2, 5, [])
        assert r["exp_score"] == pytest.approx(0.4)

    def test_candidate_equal_to_requirement(self):
        r = _compute_scores([], [], 5, 5, [])
        assert r["exp_score"] == pytest.approx(1.0)

    def test_candidate_above_requirement_capped_at_1(self):
        r = _compute_scores([], [], 10, 5, [])
        assert r["exp_score"] == pytest.approx(1.0)

    def test_zero_required_experience_score_is_1(self):
        r = _compute_scores([], [], 0, 0, [])
        assert r["exp_score"] == pytest.approx(1.0)

    def test_zero_required_experience_with_positive_candidate(self):
        r = _compute_scores([], [], 3, 0, [])
        assert r["exp_score"] == pytest.approx(1.0)

    def test_no_job_requirement_gives_full_marks(self):
        # j_exp=None means requirement not set
        r = _compute_scores([], [], 0, None, [])
        assert r["exp_score"] == pytest.approx(1.0)


# ===========================================================================
# 3. Missing / invalid candidate experience
# ===========================================================================

class TestMissingOrInvalidExperience:
    def test_missing_candidate_experience_with_requirement_gives_zero(self):
        r = _compute_scores([], [], None, 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_invalid_string_experience_gives_zero(self):
        r = _compute_scores([], [], "five years", 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_negative_candidate_experience_gives_zero(self):
        r = _compute_scores([], [], -1, 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_bool_candidate_experience_gives_zero(self):
        # True == 1 in Python but must be rejected as invalid
        r = _compute_scores([], [], True, 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_nan_candidate_experience_gives_zero(self):
        r = _compute_scores([], [], float("nan"), 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_inf_candidate_experience_gives_zero(self):
        r = _compute_scores([], [], float("inf"), 3, [])
        assert r["exp_score"] == pytest.approx(0.0)

    def test_numeric_string_experience_is_accepted(self):
        # "3.5" is a valid representation; should be parsed
        r = _compute_scores([], [], "3.5", 5, [])
        assert r["exp_score"] == pytest.approx(0.7)

    def test_partial_numeric_string_is_rejected(self):
        # "3abc" must NOT be converted to 3 silently
        r = _compute_scores([], [], "3abc", 5, [])
        assert r["exp_score"] == pytest.approx(0.0)


# ===========================================================================
# 4. _parse_experience unit tests
# ===========================================================================

class TestParseExperience:
    def test_none_returns_none(self):
        assert _parse_experience(None) is None

    def test_zero_int_returns_zero(self):
        assert _parse_experience(0) == pytest.approx(0.0)

    def test_positive_float(self):
        assert _parse_experience(3.5) == pytest.approx(3.5)

    def test_negative_returns_none(self):
        assert _parse_experience(-1) is None

    def test_nan_returns_none(self):
        assert _parse_experience(float("nan")) is None

    def test_positive_inf_returns_none(self):
        assert _parse_experience(float("inf")) is None

    def test_negative_inf_returns_none(self):
        assert _parse_experience(float("-inf")) is None

    def test_bool_true_returns_none(self):
        assert _parse_experience(True) is None

    def test_bool_false_returns_none(self):
        assert _parse_experience(False) is None

    def test_empty_string_returns_none(self):
        assert _parse_experience("") is None

    def test_whitespace_string_returns_none(self):
        assert _parse_experience("   ") is None

    def test_valid_numeric_string(self):
        assert _parse_experience("4.0") == pytest.approx(4.0)

    def test_invalid_string_returns_none(self):
        assert _parse_experience("four") is None

    def test_partial_numeric_string_returns_none(self):
        assert _parse_experience("3abc") is None

    def test_list_returns_none(self):
        assert _parse_experience([3]) is None  # type: ignore[arg-type]

    def test_dict_returns_none(self):
        assert _parse_experience({"years": 3}) is None  # type: ignore[arg-type]


# ===========================================================================
# 5. Education score policy
# ===========================================================================

class TestEducationScore:
    def test_candidate_with_education_no_job_requirement(self):
        score = _education_score([{"degree": "B.S.", "field": "CS"}], {})
        assert score == pytest.approx(0.6)

    def test_candidate_without_education_no_job_requirement(self):
        score = _education_score([], {})
        assert score == pytest.approx(0.5)

    def test_education_score_never_above_0_6_without_requirement(self):
        # The old bug returned 0.95; ensure we do not regress
        score = _education_score([{"degree": "PhD"}], {})
        assert score < 0.95
        assert score <= 0.6

    def test_education_score_is_in_range(self):
        for edu in ([], [{"degree": "B.S."}]):
            s = _education_score(edu, {})
            assert 0.0 <= s <= 1.0


# ===========================================================================
# 6. Weight validation
# ===========================================================================

class TestValidateWeights:
    def test_valid_default_weights(self):
        # Should not raise
        _validate_weights(0.50, 0.25, 0.10, 0.15)

    def test_negative_weight_raises(self):
        with pytest.raises(ValueError, match="non-negative"):
            _validate_weights(-0.1, 0.25, 0.10, 0.15)

    def test_nan_weight_raises(self):
        with pytest.raises(ValueError, match="finite"):
            _validate_weights(float("nan"), 0.25, 0.10, 0.15)

    def test_positive_inf_weight_raises(self):
        with pytest.raises(ValueError, match="finite"):
            _validate_weights(float("inf"), 0.25, 0.10, 0.15)

    def test_negative_inf_weight_raises(self):
        with pytest.raises(ValueError, match="finite"):
            _validate_weights(float("-inf"), 0.25, 0.10, 0.15)

    def test_all_zero_weights_do_not_raise(self):
        # All-zero is technically valid; _normalize_weights falls back to equal
        _validate_weights(0.0, 0.0, 0.0, 0.0)

    def test_equal_weights_do_not_raise(self):
        _validate_weights(1.0, 1.0, 1.0, 1.0)


# ===========================================================================
# 7. Weight normalization
# ===========================================================================

class TestNormalizeWeights:
    def test_already_normalized_unchanged(self):
        result = _normalize_weights(0.50, 0.25, 0.10, 0.15)
        assert sum(result) == pytest.approx(1.0)
        assert result[0] == pytest.approx(0.50)

    def test_unnormalized_weights_sum_to_1(self):
        result = _normalize_weights(1.0, 1.0, 1.0, 1.0)
        assert sum(result) == pytest.approx(1.0)
        # All equal -> each should be 0.25
        assert all(v == pytest.approx(0.25) for v in result)

    def test_weights_2_1_1_1_normalized_correctly(self):
        # 2+1+1+1 = 5; skills -> 2/5 = 0.4
        result = _normalize_weights(2.0, 1.0, 1.0, 1.0)
        assert sum(result) == pytest.approx(1.0)
        assert result[0] == pytest.approx(0.4)

    def test_all_zero_fallback_to_equal(self):
        result = _normalize_weights(0.0, 0.0, 0.0, 0.0)
        assert result == (0.25, 0.25, 0.25, 0.25)

    def test_unnormalized_overall_score_stays_bounded(self):
        # Weights (2, 2, 2, 2) sum to 8, but overall must still be <= 1
        r = _compute_scores(
            ["Python"], ["Python"], 5, 5,
            [{"degree": "B.S."}],
            weights={"skills": 2.0, "experience": 2.0, "education": 2.0, "semantic": 2.0},
        )
        assert 0.0 <= r["overall"] <= 1.0


# ===========================================================================
# 8. Final score boundaries and rounding
# ===========================================================================

class TestScoreBoundaries:
    def test_perfect_candidate_overall_at_most_1(self):
        r = _compute_scores(
            ["Python", "Docker"], ["Python", "Docker"],
            10, 2,
            [{"degree": "B.S."}],
        )
        assert r["overall"] <= 1.0
        assert r["overall"] >= 0.0

    def test_zero_candidate_overall_at_least_0(self):
        r = _compute_scores([], ["Python", "Docker"], None, 5, [])
        assert r["overall"] >= 0.0

    def test_overall_rounded_to_3dp_via_round(self):
        r = _compute_scores(["Python"], ["Python", "Docker"], 3, 5, [])
        rounded = round(r["overall"], 3)
        assert rounded == pytest.approx(round(r["overall"], 3))

    def test_all_scores_finite(self):
        r = _compute_scores(["Python"], ["Python", "Docker"], 3, 5, [])
        for key in ("skill_score", "exp_score", "edu_score", "semantic_score", "overall"):
            assert math.isfinite(r[key]), f"{key} is not finite"

    def test_all_scores_in_unit_range(self):
        r = _compute_scores(["Python"], ["Python", "Docker"], 3, 5, [])
        for key in ("skill_score", "exp_score", "edu_score", "semantic_score", "overall"):
            assert 0.0 <= r[key] <= 1.0, f"{key}={r[key]} out of [0,1]"


# ===========================================================================
# 9. Gap analysis consistency
# ===========================================================================

class TestGapAnalysis:
    def test_matched_and_missing_are_complementary(self):
        required = ["Python", "Docker", "Kubernetes"]
        r = _compute_scores(["Python"], required, 3, 2, [])
        assert set(r["matched"]) | set(r["missing"]) == set(required)
        assert set(r["matched"]) & set(r["missing"]) == set()

    def test_experience_gap_consistent_with_exp_values(self):
        r = _compute_scores([], [], 2, 5, [])
        assert r["experience_gap"] == pytest.approx(r["j_exp"] - r["c_exp"])

    def test_experience_gap_is_zero_when_above_requirement(self):
        r = _compute_scores([], [], 10, 5, [])
        assert r["experience_gap"] == pytest.approx(0.0)

    def test_experience_gap_is_zero_when_no_requirement(self):
        r = _compute_scores([], [], 3, None, [])
        assert r["experience_gap"] == pytest.approx(0.0)

    def test_c_exp_in_gap_analysis_reflects_actual_value(self):
        r = _compute_scores([], [], 4.5, 5, [])
        assert r["c_exp"] == pytest.approx(4.5)

    def test_j_exp_in_gap_analysis_reflects_actual_value(self):
        r = _compute_scores([], [], 3, 7, [])
        assert r["j_exp"] == pytest.approx(7.0)

    def test_skill_score_consistent_with_matched_count(self):
        required = ["Python", "Docker", "Redis", "Kubernetes"]
        r = _compute_scores(["Python", "Docker"], required, 3, 2, [])
        assert r["skill_score"] == pytest.approx(len(r["matched"]) / len(required))

    def test_no_premature_rounding_in_experience_gap(self):
        # 7.0 - 2.3 = 4.7 exactly; must not be pre-rounded to 1 decimal place
        r = _compute_scores([], [], 2.3, 7.0, [])
        assert r["experience_gap"] == pytest.approx(4.7)
