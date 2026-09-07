"""Gap analyser — identify missing required skills."""

from typing import Any, Dict, List


class GapAnalyzer:
    def analyze(
        self,
        candidate_skills: List[Dict[str, Any]],
        required_skills: List[Dict[str, Any]],
        threshold: float = 0.70,
    ) -> Dict[str, Any]:
        candidate_ids = {s.get("skill_id") for s in candidate_skills}
        missing, present = [], []

        for req in required_skills:
            if req.get("skill_id") in candidate_ids:
                present.append(req)
            else:
                missing.append(req)

        return {
            "missing": missing,
            "present": present,
            "coverage": len(present) / max(len(required_skills), 1),
        }
