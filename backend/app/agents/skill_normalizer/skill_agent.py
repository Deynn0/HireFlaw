"""Skill Normaliser Agent — maps raw skills to taxonomy nodes."""

from typing import Any

from app.agents.base.agent_context import AgentContext
from app.agents.base.agent_result import AgentResult
from app.agents.base.base_agent import BaseAgent
from app.agents.skill_normalizer.emerging_skill_detector import EmergingSkillDetector
from app.agents.skill_normalizer.hierarchy_inference import HierarchyInference
from app.agents.skill_normalizer.proficiency_estimator import ProficiencyEstimator
from app.agents.skill_normalizer.synonym_mapper import SynonymMapper


class SkillAgent(BaseAgent):
    name = "skill_agent"

    def __init__(self, context: AgentContext) -> None:
        super().__init__(context)
        self._mapper = SynonymMapper(auto_load=True)
        self._hierarchy = HierarchyInference()
        self._proficiency = ProficiencyEstimator()
        self._emerging = EmergingSkillDetector()

    async def run(self, **kwargs: Any) -> AgentResult:
        raw_skills: list[str] = kwargs["raw_skills"]
        experience_text: str = kwargs.get("experience_text", "")
        normalised = []
        emerging = []

        for raw_skill in raw_skills:
            result = await self._mapper.map(raw_skill)
            if result:
                proficiency = self._proficiency.estimate(raw_skill, experience_text)
                parent = self._hierarchy.infer_parent(result["skill_id"])
                normalised.append({
                    "raw": raw_skill,
                    "skill_id": result["skill_id"],
                    "canonical_name": result["canonical_name"],
                    "proficiency": proficiency,
                    "parent_id": parent,
                    "confidence": result["confidence"],
                })
            else:
                emerging.append(raw_skill)

        await self._emerging.flag(emerging)

        return AgentResult(
            success=True,
            data={"normalised_skills": normalised, "emerging_skills": emerging},
            metadata={"total": len(raw_skills), "matched": len(normalised), "emerging": len(emerging)},
        )
