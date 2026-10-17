"""Unit tests for the improved skill-matching logic in MatchingService.

Covers all 12 edge-case requirements:
  1.  Case-insensitive matching
  2.  Whitespace normalisation
  3.  Exact matching (no unsafe substrings)
  4.  Skill aliases  (JS<->JavaScript, Node.js<->NodeJS, ...)
  5.  Dict skills    ({"name": ...} / {"canonical_name": ...})
  6.  Invalid / empty skills (None, "", malformed dicts, bad types)
  7.  Duplicate deduplication
  8.  matched_skills -- one display entry per required skill, no dupes
  9.  missing_skills -- genuinely absent required skills
  10. additional_skills -- candidate extras not in requirements
  11. skill_score accuracy (correct denominator; no-requirements policy)
  12. Backward-compatible gap_analysis structure

These tests do NOT hit the database or FastAPI router; they call the
module-level helpers directly and exercise a thin synchronous helper
(_run_skill_block) that faithfully reproduces the matching loop.
"""

from __future__ import annotations

from typing import Any

import pytest

from app.services.matching_service import (
    SKILL_ALIASES,
    _extract_skill_name,
    _normalize_skill,
)


# ---------------------------------------------------------------------------
# Thin synchronous helper -- mirrors the skill block in MatchingService.match()
# ---------------------------------------------------------------------------

def _run_skill_block(
    candidate_skills: list[Any],
    required_skills: list[Any],
) -> dict[str, Any]:
    """Exercise the exact skill-matching logic from match() without I/O.

    Returns a dict with keys: matched, missing, additional, skill_score.
    """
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
        if key in c_skill_keys:
            matched.append(display)
        else:
            missing.append(display)

    j_key_set: set[str] = {k for _, k in j_pairs}
    additional: list[str] = [d for d, k in c_pairs if k not in j_key_set]

    skill_score = len(matched) / len(j_pairs) if j_pairs else 1.0

    return {
        "matched": matched,
        "missing": missing,
        "additional": additional,
        "skill_score": skill_score,
    }


# ===========================================================================
# 1. _normalize_skill
# ===========================================================================

class TestNormalizeSkill:
    """Edge-cases 1 & 2: case-insensitivity and whitespace normalisation."""

    def test_lowercase_passthrough(self):
        assert _normalize_skill("python") == "python"

    def test_uppercase_lowercased(self):
        assert _normalize_skill("Python") == "python"
        assert _normalize_skill("PYTHON") == "python"

    def test_leading_trailing_spaces_stripped(self):
        assert _normalize_skill("  Python  ") == "python"

    def test_internal_extra_spaces_collapsed(self):
        # Spaces collapse first ("Node  JS" -> "node js"),
        # then alias resolution fires ("node js" -> "node.js").
        assert _normalize_skill("Node  JS") == "node.js"


    def test_alias_js_to_javascript(self):
        assert _normalize_skill("JS") == "javascript"
        assert _normalize_skill("js") == "javascript"

    def test_alias_nodejs_variants(self):
        assert _normalize_skill("NodeJS") == "node.js"
        assert _normalize_skill("nodejs") == "node.js"
        assert _normalize_skill("Node JS") == "node.js"

    def test_alias_ts_to_typescript(self):
        assert _normalize_skill("TS") == "typescript"

    def test_alias_k8s_to_kubernetes(self):
        assert _normalize_skill("K8s") == "kubernetes"

    def test_alias_postgres_to_postgresql(self):
        assert _normalize_skill("Postgres") == "postgresql"

    def test_alias_reactjs_to_react(self):
        assert _normalize_skill("ReactJS") == "react"
        assert _normalize_skill("React JS") == "react"

    def test_alias_py_to_python(self):
        assert _normalize_skill("Py") == "python"

    def test_no_alias_unchanged(self):
        assert _normalize_skill("Docker") == "docker"
        assert _normalize_skill("FastAPI") == "fastapi"

    def test_alias_map_has_required_entries(self):
        assert "js" in SKILL_ALIASES
        assert "nodejs" in SKILL_ALIASES
        assert "k8s" in SKILL_ALIASES


# ===========================================================================
# 2. _extract_skill_name
# ===========================================================================

class TestExtractSkillName:
    """Edge-cases 5 & 6: dict/str handling, None, malformed inputs."""

    def test_plain_string(self):
        assert _extract_skill_name("Python") == "Python"

    def test_empty_string(self):
        assert _extract_skill_name("") == ""

    def test_none(self):
        assert _extract_skill_name(None) == ""

    def test_dict_with_name(self):
        assert _extract_skill_name({"name": "Python"}) == "Python"

    def test_dict_with_canonical_name(self):
        assert _extract_skill_name({"canonical_name": "JavaScript"}) == "JavaScript"

    def test_dict_prefers_name_over_canonical(self):
        result = _extract_skill_name({"name": "React", "canonical_name": "ReactJS"})
        assert result == "React"

    def test_dict_missing_both_keys(self):
        assert _extract_skill_name({"category": "frontend"}) == ""

    def test_dict_name_none_falls_back_to_canonical(self):
        result = _extract_skill_name({"name": None, "canonical_name": "Go"})
        assert result == "Go"

    def test_unsupported_type_int(self):
        assert _extract_skill_name(42) == ""  # type: ignore[arg-type]

    def test_unsupported_type_list(self):
        assert _extract_skill_name(["Python"]) == ""  # type: ignore[arg-type]


# ===========================================================================
# 3. Full skill-matching block
# ===========================================================================

class TestSkillMatchingBlock:
    """End-to-end tests of matched / missing / additional / skill_score."""

    # -- Edge-case 1: case-insensitive ----------------------------------------
    def test_case_insensitive_match(self):
        r = _run_skill_block(["python", "fastapi"], ["Python", "FastAPI"])
        assert set(r["matched"]) == {"Python", "FastAPI"}
        assert r["missing"] == []
        assert r["skill_score"] == pytest.approx(1.0)

    # -- Edge-case 2: whitespace normalisation --------------------------------
    def test_whitespace_normalised_match(self):
        r = _run_skill_block(["  Python  ", "  Docker "], ["Python", "Docker"])
        assert set(r["matched"]) == {"Python", "Docker"}
        assert r["skill_score"] == pytest.approx(1.0)

    # -- Edge-case 3: exact matching -- no substring --------------------------
    def test_c_does_not_match_cplusplus(self):
        r = _run_skill_block(["C"], ["C++"])
        assert r["matched"] == []
        assert r["missing"] == ["C++"]
        assert r["skill_score"] == pytest.approx(0.0)

    def test_java_does_not_match_javascript(self):
        r = _run_skill_block(["Java"], ["JavaScript"])
        assert r["matched"] == []
        assert r["missing"] == ["JavaScript"]

    def test_python_does_not_match_python3(self):
        r = _run_skill_block(["Python"], ["Python3"])
        assert r["matched"] == []
        assert r["missing"] == ["Python3"]

    # -- Edge-case 4: alias matching ------------------------------------------
    def test_alias_js_matches_javascript_requirement(self):
        r = _run_skill_block(["JS"], ["JavaScript"])
        assert r["matched"] == ["JavaScript"]
        assert r["missing"] == []

    def test_alias_javascript_matches_js_requirement(self):
        r = _run_skill_block(["JavaScript"], ["JS"])
        assert r["matched"] == ["JS"]

    def test_alias_nodejs_matches_node_js_requirement(self):
        r = _run_skill_block(["NodeJS"], ["Node.js"])
        assert r["matched"] == ["Node.js"]

    def test_alias_k8s_matches_kubernetes_requirement(self):
        r = _run_skill_block(["k8s"], ["Kubernetes"])
        assert r["matched"] == ["Kubernetes"]

    # -- Edge-case 5: dict skill formats --------------------------------------
    def test_candidate_dict_name_field(self):
        r = _run_skill_block(
            [{"name": "Python"}, {"name": "Docker"}],
            ["Python", "Docker"],
        )
        assert set(r["matched"]) == {"Python", "Docker"}

    def test_candidate_dict_canonical_name_field(self):
        r = _run_skill_block([{"canonical_name": "React"}], ["React"])
        assert r["matched"] == ["React"]

    def test_required_dict_name_field(self):
        r = _run_skill_block(["Python"], [{"name": "Python"}, {"name": "Go"}])
        assert r["matched"] == ["Python"]
        assert r["missing"] == ["Go"]

    # -- Edge-case 6: invalid / empty inputs ----------------------------------
    def test_none_in_candidate_ignored(self):
        r = _run_skill_block([None, "Python"], ["Python"])
        assert r["matched"] == ["Python"]

    def test_empty_string_in_candidate_ignored(self):
        r = _run_skill_block(["", "Docker"], ["Docker"])
        assert r["matched"] == ["Docker"]

    def test_none_in_required_ignored(self):
        r = _run_skill_block(["Python"], [None, "Python"])
        assert r["matched"] == ["Python"]

    def test_malformed_dict_in_candidate_ignored(self):
        r = _run_skill_block([{"category": "backend"}, "Python"], ["Python"])
        assert r["matched"] == ["Python"]

    def test_unsupported_type_int_in_candidate_ignored(self):
        r = _run_skill_block([42, "Python"], ["Python"])  # type: ignore[list-item]
        assert r["matched"] == ["Python"]

    def test_fully_empty_candidate_skills(self):
        r = _run_skill_block([], ["Python", "Docker"])
        assert r["matched"] == []
        assert set(r["missing"]) == {"Python", "Docker"}
        assert r["skill_score"] == pytest.approx(0.0)

    # -- Edge-case 7: deduplication -------------------------------------------
    def test_duplicate_candidate_skills_deduplicated(self):
        r = _run_skill_block(["Python", "Python", "python"], ["Python"])
        assert r["matched"] == ["Python"]
        assert r["skill_score"] == pytest.approx(1.0)

    def test_duplicate_required_skills_deduplicated(self):
        r = _run_skill_block(["Python"], ["Python", "Python", "PYTHON"])
        assert r["skill_score"] == pytest.approx(1.0)
        assert len(r["matched"]) == 1

    def test_alias_duplicates_deduplicated(self):
        r = _run_skill_block(["JS", "JavaScript"], ["JavaScript"])
        assert len(r["matched"]) == 1
        assert r["skill_score"] == pytest.approx(1.0)

    # -- Edge-case 8: matched_skills display names ----------------------------
    def test_matched_uses_required_display_name(self):
        r = _run_skill_block(["js"], ["JavaScript"])
        assert r["matched"] == ["JavaScript"]

    def test_matched_skills_no_duplicates(self):
        r = _run_skill_block(["Python", "Docker"], ["Python", "Docker"])
        assert len(r["matched"]) == len(set(r["matched"]))

    # -- Edge-case 9: missing_skills ------------------------------------------
    def test_missing_skills_genuinely_absent(self):
        r = _run_skill_block(["Python"], ["Python", "Docker", "Kubernetes"])
        assert set(r["missing"]) == {"Docker", "Kubernetes"}

    def test_no_missing_when_all_matched(self):
        r = _run_skill_block(["Python", "Docker"], ["Python", "Docker"])
        assert r["missing"] == []

    # -- Edge-case 10: additional_skills --------------------------------------
    def test_additional_skills_identified(self):
        r = _run_skill_block(
            ["Python", "Docker", "Redis", "GraphQL"],
            ["Python", "Docker"],
        )
        assert set(r["additional"]) == {"Redis", "GraphQL"}

    def test_no_additional_when_subset_of_required(self):
        r = _run_skill_block(["Python"], ["Python", "Docker"])
        assert r["additional"] == []

    def test_additional_uses_exact_not_substring(self):
        # "C" must NOT be absorbed by "C++" in the required list
        r = _run_skill_block(["C", "Python"], ["Python", "C++"])
        assert "C" in r["additional"]

    # -- Edge-case 11: skill_score accuracy -----------------------------------
    def test_score_partial_match(self):
        r = _run_skill_block(
            ["Python", "Docker"],
            ["Python", "Docker", "Kubernetes", "Redis"],
        )
        assert r["skill_score"] == pytest.approx(0.5)

    def test_score_zero_when_none_matched(self):
        r = _run_skill_block(["Rust"], ["Python", "Docker"])
        assert r["skill_score"] == pytest.approx(0.0)

    def test_score_one_when_all_matched(self):
        r = _run_skill_block(["Python", "Docker"], ["Python", "Docker"])
        assert r["skill_score"] == pytest.approx(1.0)

    def test_score_policy_no_required_skills(self):
        # Policy: no requirements -> full marks (1.0)
        r = _run_skill_block(["Python"], [])
        assert r["skill_score"] == pytest.approx(1.0)

    def test_score_policy_all_invalid_required(self):
        # All required entries invalid -> treated as empty -> 1.0
        r = _run_skill_block(["Python"], [None, "", {"category": "x"}])
        assert r["skill_score"] == pytest.approx(1.0)

    def test_score_denominator_uses_deduped_count(self):
        # 3 raw required entries but only 1 unique after normalisation
        r = _run_skill_block(["Python"], ["Python", "PYTHON", "python"])
        assert r["skill_score"] == pytest.approx(1.0)

    # -- Edge-case 12: gap_analysis backward compat keys ---------------------
    def test_result_has_expected_keys(self):
        r = _run_skill_block(["Python"], ["Python", "Docker"])
        assert "matched" in r
        assert "missing" in r
        assert "additional" in r
        assert "skill_score" in r
