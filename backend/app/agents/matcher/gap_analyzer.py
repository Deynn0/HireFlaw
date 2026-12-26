
"""Gap analyzer — identify missing required skills."""

from typing import Any


class GapAnalyzer:

    def analyze(
        self,
        candidate_skills: list[dict[str, Any]],
        required_skills: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Compare candidate skills with job-required skills.

        Returns:
            - present: Skills the candidate already has.
            - missing: Skills the candidate needs to learn.
            - coverage: Percentage of required skills matched.
        """

        # Handle empty input
        if not required_skills:
            return {
                "missing": [],
                "present": [],
                "coverage": 1.0,
            }

        # Collect valid candidate skill IDs
        candidate_ids = {
            skill.get("skill_id")
            for skill in candidate_skills
            if isinstance(skill, dict)
            and skill.get("skill_id") is not None
        }

        missing = []
        present = []

        # Compare each required skill with candidate skills
        for required_skill in required_skills:

            # Skip invalid skill records
            if not isinstance(required_skill, dict):
                continue

            skill_id = required_skill.get("skill_id")

            if skill_id is None:
                missing.append(required_skill)
                continue

            if skill_id in candidate_ids:
                present.append(required_skill)
            else:
                missing.append(required_skill)

        # Calculate skill coverage
        total_required = len(present) + len(missing)

        coverage = len(present) / total_required if total_required else 1.0

        return {
            "missing": missing,
            "present": present,
            "coverage": round(coverage, 2),
        }

