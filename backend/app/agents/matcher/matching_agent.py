"""Matching agent — score a candidate against a job description."""

from typing import Any, Dict

from app.agents.base.agent_context import AgentContext
from app.agents.base.agent_result import AgentResult
from app.agents.base.base_agent import BaseAgent
from app.agents.matcher.embedding_matcher import EmbeddingMatcher
from app.agents.matcher.experience_scorer import ExperienceScorer
from app.agents.matcher.weighted_scorer import WeightedScorer
from app.agents.matcher.gap_analyzer import GapAnalyzer


class MatchingAgent(BaseAgent):
    name = "matching_agent"

    DEFAULT_WEIGHTS = {"skills": 0.50, "experience": 0.25, "education": 0.10, "semantic": 0.15}

    def __init__(self, context: AgentContext) -> None:
        super().__init__(context)
        self._embedding_matcher = EmbeddingMatcher(context.embedding_service)
        self._experience_scorer = ExperienceScorer()
        self._weighted_scorer = WeightedScorer()
        self._gap_analyzer = GapAnalyzer()

    async def run(
        self,
        candidate: Dict[str, Any],
        job: Dict[str, Any],
        weights: Dict[str, float] | None = None,
        **kwargs: Any,
    ) -> AgentResult:
        weights = weights or self.DEFAULT_WEIGHTS

        semantic_score = await self._embedding_matcher.score(candidate, job)
        experience_score = self._experience_scorer.score(candidate, job)
        gap_analysis = self._gap_analyzer.analyze(candidate["skills"], job["required_skills"])

        skill_score = 1.0 - (len(gap_analysis["missing"]) / max(len(job["required_skills"]), 1))

        overall = self._weighted_scorer.compute(
            skill_score=skill_score,
            experience_score=experience_score,
            education_score=0.7,  # placeholder
            semantic_score=semantic_score,
            weights=weights,
        )

        return AgentResult(
            success=True,
            data={
                "overall_score": overall,
                "skill_score": skill_score,
                "experience_score": experience_score,
                "semantic_score": semantic_score,
                "gap_analysis": gap_analysis,
            },
        )
