"""Emerging skill detector — flag unrecognised skills for taxonomy review."""

import structlog
from typing import List

logger = structlog.get_logger(__name__)


class EmergingSkillDetector:
    async def flag(self, skills: List[str]) -> None:
        """Log and persist emerging skills not found in taxonomy."""
        if not skills:
            return
        logger.info("emerging_skills_detected", count=len(skills), skills=skills)
        # TODO: persist to `emerging_skills` staging table for human review
