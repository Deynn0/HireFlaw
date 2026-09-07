"""Weighted score combiner."""

from typing import Dict


class WeightedScorer:
    def compute(
        self,
        skill_score: float,
        experience_score: float,
        education_score: float,
        semantic_score: float,
        weights: Dict[str, float],
    ) -> float:
        total = (
            weights.get("skills", 0.5) * skill_score
            + weights.get("experience", 0.25) * experience_score
            + weights.get("education", 0.10) * education_score
            + weights.get("semantic", 0.15) * semantic_score
        )
        return round(min(max(total, 0.0), 1.0), 4)
