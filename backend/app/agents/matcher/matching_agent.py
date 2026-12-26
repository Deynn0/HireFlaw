
"""Matching agent — score a candidate against a job description."""

from typing import Any

from app.agents.base.agent_context import AgentContext
from app.agents.base.agent_result import AgentResult
from app.agents.base.base_agent import BaseAgent
from app.agents.matcher.embedding_matcher import EmbeddingMatcher
from app.agents.matcher.experience_scorer import ExperienceScorer
from app.agents.matcher.gap_analyzer import GapAnalyzer
from app.agents.matcher.weighted_scorer import WeightedScorer


class MatchingAgent(BaseAgent):
    name = "matching_agent"

    DEFAULT_WEIGHTS = {
        "skills": 0.50,
        "experience": 0.25,
        "education": 0.10,
        "semantic": 0.15,
    }

    def __init__(self, context: AgentContext) -> None:
        super().__init__(context)

        self._embedding_matcher = EmbeddingMatcher(
            context.embedding_service
        )
        self._experience_scorer = ExperienceScorer()
        self._weighted_scorer = WeightedScorer()
        self._gap_analyzer = GapAnalyzer()

    async def run(self, **kwargs: Any) -> AgentResult:
        candidate: dict[str, Any] = kwargs["candidate"]
        job: dict[str, Any] = kwargs["job"]
        weights: dict[str, float] | None = kwargs.get("weights")

        # 1. Validate required input fields
        candidate_skills = candidate.get("skills", [])
        required_skills = job.get("required_skills", [])

        if not isinstance(candidate_skills, list):
            raise ValueError("Candidate skills must be a list.")

        if not isinstance(required_skills, list):
            raise ValueError("Required skills must be a list.")

        # 2. Get and validate scoring weights
        scoring_weights = (
            self.DEFAULT_WEIGHTS.copy()
            if weights is None
            else weights.copy()
        )

        if set(scoring_weights) != set(self.DEFAULT_WEIGHTS):
            raise ValueError("Invalid scoring weight keys.")

        if any(
            not isinstance(value, (int, float))
            or isinstance(value, bool)
            or not 0 <= value <= 1
            for value in scoring_weights.values()
        ):
            raise ValueError("Weights must be between 0 and 1.")

        total_weight = sum(scoring_weights.values())

        if total_weight <= 0:
            raise ValueError("Total weight must be greater than zero.")

        # Normalize weights so their total becomes 1
        scoring_weights = {
            key: value / total_weight
            for key, value in scoring_weights.items()
        }

        # 3. Analyze missing and present skills
        gap_analysis = self._gap_analyzer.analyze(
            candidate_skills,
            required_skills,
        )

        skill_score = gap_analysis["coverage"]

        # 4. Calculate experience score
        raw_experience_score = self._experience_scorer.score(
            candidate,
            job,
        )
        experience_score = raw_experience_score if raw_experience_score is not None else 0.0

        # 5. Calculate semantic similarity
        semantic_score = await self._embedding_matcher.score(
            candidate,
            job,
        )

        # 6. Education score (placeholder until EducationScorer is implemented)
        education_score = 0.7

        # 7. Calculate final weighted score
        overall_score = self._weighted_scorer.compute(
            skill_score=skill_score,
            experience_score=experience_score,
            education_score=education_score,
            semantic_score=semantic_score,
            weights=scoring_weights,
        )

        # 8. Return matching results
        return AgentResult(
            success=True,
            data={
                "overall_score": overall_score,
                "skill_score": skill_score,
                "experience_score": experience_score,
                "education_score": education_score,
                "semantic_score": semantic_score,
                "gap_analysis": gap_analysis,
            },
        )
