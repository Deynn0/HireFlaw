"""Proficiency estimator — infer skill level from surrounding context."""

import re


LEVEL_PATTERNS = {
    5: [r"expert", r"lead", r"principal", r"architect", r"\d{5,}\+?\s*(?:hours|hrs)"],
    4: [r"senior", r"advanced", r"proficient", r"5\+?\s*years?"],
    3: [r"intermediate", r"mid.?level", r"3.?4\s*years?"],
    2: [r"junior", r"basic", r"familiar", r"1.?2\s*years?"],
    1: [r"beginner", r"learning", r"exposure", r"some experience"],
}


class ProficiencyEstimator:
    def __init__(self) -> None:
        self._compiled = {
            level: [re.compile(p, re.IGNORECASE) for p in patterns]
            for level, patterns in LEVEL_PATTERNS.items()
        }

    def estimate(self, skill_name: str, context_text: str) -> int:
        """Return estimated proficiency level 1–5 (default 3)."""
        window = self._extract_window(skill_name, context_text, chars=200)
        for level in sorted(self._compiled.keys(), reverse=True):
            for pattern in self._compiled[level]:
                if pattern.search(window):
                    return level
        return 3  # default intermediate

    def _extract_window(self, skill: str, text: str, chars: int) -> str:
        idx = text.lower().find(skill.lower())
        if idx == -1:
            return text[:chars]
        start = max(0, idx - chars // 2)
        end = min(len(text), idx + chars // 2)
        return text[start:end]
