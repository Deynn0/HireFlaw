
"""Experience scorer — compare candidate years vs. job requirements."""

import math
from typing import Any, Dict, Optional


class ExperienceScorer:
    """Calculate candidate experience match against job requirements."""

    OVERQUALIFICATION_THRESHOLD = 3.0
    OVERQUALIFICATION_PENALTY = 0.9

    def score(
        self,
        candidate: Dict[str, Any],
        job: Dict[str, Any],
    ) -> Optional[float]:
        """Return experience match score between 0.0 and 1.0.

        Returns None when experience information is missing or invalid.
        """

        # 1. Validate input dictionaries
        if not isinstance(candidate, dict) or not isinstance(job, dict):
            return None

        # 2. Extract experience values
        candidate_years = self._parse_years(
            candidate.get("years_experience")
        )
        required_years = self._parse_years(
            job.get("min_experience_years")
        )

        # 3. Validate extracted values
        if candidate_years is None or required_years is None:
            return None

        if candidate_years < 0 or required_years < 0:
            return None

        # 4. No minimum experience requirement
        if required_years == 0:
            return 1.0

        # 5. Calculate experience ratio
        ratio = candidate_years / required_years

        # 6. Cap score at 1.0
        score = min(1.0, ratio)

        # 7. Apply overqualification penalty
        if ratio > self.OVERQUALIFICATION_THRESHOLD:
            score *= self.OVERQUALIFICATION_PENALTY

        return round(score, 4)

    @staticmethod
    def _parse_years(value: Any) -> Optional[float]:
        """Safely convert experience values into float."""

        if value is None or isinstance(value, bool):
            return None

        try:
            years = float(value)
        except (TypeError, ValueError, OverflowError):
            return None

        if not math.isfinite(years):
            return None

        return years

