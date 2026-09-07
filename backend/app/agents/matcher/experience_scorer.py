"""Experience scorer — compare candidate years vs. job requirements."""


class ExperienceScorer:
    def score(self, candidate: dict, job: dict) -> float:
        candidate_years = float(candidate.get("years_experience", 0) or 0)
        required_years = float(job.get("min_experience_years", 0) or 0)
        if required_years == 0:
            return 1.0
        ratio = candidate_years / required_years
        score = min(1.0, ratio)
        if ratio > 3:
            score *= 0.9  # slight penalty for severe over-qualification
        return round(score, 4)
