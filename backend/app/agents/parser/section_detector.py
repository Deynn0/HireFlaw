"""Section detector — identify resume sections from raw text."""

import re
from typing import Dict, List

SECTION_HEADERS = {
    "summary": [r"summary", r"objective", r"profile", r"about"],
    "experience": [r"experience", r"work history", r"employment", r"career"],
    "education": [r"education", r"academic", r"qualifications"],
    "skills": [r"skills", r"technical skills", r"competencies", r"technologies"],
    "certifications": [r"certifications?", r"certificates?", r"licenses?"],
    "projects": [r"projects?", r"portfolio"],
    "publications": [r"publications?", r"papers?", r"research"],
}


class SectionDetector:
    def __init__(self) -> None:
        self._patterns: Dict[str, re.Pattern] = {
            key: re.compile("|".join(patterns), re.IGNORECASE)
            for key, patterns in SECTION_HEADERS.items()
        }

    def detect(self, text: str) -> Dict[str, str]:
        """Return a mapping of section_name -> section_text."""
        lines = text.splitlines()
        sections: Dict[str, List[str]] = {}
        current_section = "header"
        sections[current_section] = []

        for line in lines:
            stripped = line.strip()
            matched_section = self._match_section(stripped)
            if matched_section:
                current_section = matched_section
                sections[current_section] = []
            else:
                sections.setdefault(current_section, []).append(line)

        return {k: "\n".join(v).strip() for k, v in sections.items() if v}

    def _match_section(self, line: str) -> str | None:
        for section, pattern in self._patterns.items():
            if pattern.fullmatch(line.rstrip(":")):
                return section
        return None
