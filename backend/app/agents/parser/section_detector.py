"""Section detector — identify resume sections from raw text."""

import re
from typing import Dict, List, Optional, Tuple

SECTION_HEADERS = {
    "summary": [r"summary", r"professional summary", r"executive summary", r"objective", r"profile", r"about me", r"about"],
    "experience": [r"experience", r"work experience", r"work history", r"employment history", r"employment", r"career"],
    "education": [r"education", r"academic background", r"academic history", r"academic", r"qualifications"],
    "skills": [r"skills", r"technical skills", r"core competencies", r"competencies", r"technologies", r"tools & technologies", r"areas of expertise"],
    "certifications": [r"certifications?", r"certificates?", r"licenses?"],
    "projects": [r"projects?", r"portfolio", r"key projects"],
    "publications": [r"publications?", r"papers?", r"research"],
}


class SectionDetector:
    def __init__(self) -> None:
        self._patterns: Dict[str, re.Pattern] = {
            key: re.compile(r"^(?:[-#*•_=\s]*)\b(?:" + "|".join(patterns) + r")\b(?:[-#*•_=\s:]*)$", re.IGNORECASE)
            for key, patterns in SECTION_HEADERS.items()
        }
        # Secondary patterns for merged / inline headers (e.g. "GPA: 3.4 SKILLS")
        self._inline_patterns: Dict[str, re.Pattern] = {
            key: re.compile(r"\b(?:" + "|".join(patterns) + r")(?:\s*[:\-–—]?\s*)$", re.IGNORECASE)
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
            if not stripped:
                continue

            # 1. Check exact full match
            matched_section = self._match_section(stripped)
            if matched_section:
                current_section = matched_section
                sections.setdefault(current_section, [])
                continue

            # 2. Check inline / merged header (e.g., "GPA: 3.4/4.0(unofficial) SKILLS")
            inline_match = self._match_inline_section(stripped)
            if inline_match:
                prefix, matched_sec = inline_match
                if prefix:
                    sections.setdefault(current_section, []).append(prefix)
                current_section = matched_sec
                sections.setdefault(current_section, [])
                continue

            sections.setdefault(current_section, []).append(line)

        return {k: "\n".join(v).strip() for k, v in sections.items() if v}

    def _match_section(self, line: str) -> Optional[str]:
        cleaned = re.sub(r"^[\s#*\-•_=>]+", "", line).strip().rstrip(":")
        for section, pattern in self._patterns.items():
            if pattern.fullmatch(cleaned):
                return section
        return None

    def _match_inline_section(self, line: str) -> Optional[Tuple[str, str]]:
        """Detect section headers that were merged with preceding text on the same line."""
        for section, pattern in self._inline_patterns.items():
            m = pattern.search(line)
            if m and m.start() > 0:
                prefix = line[:m.start()].strip()
                # If prefix ends with reasonable content and matched token is an isolated header
                matched_token = line[m.start():].strip().rstrip(":")
                # Ensure matched token is indeed a valid header name
                for exact_pat in SECTION_HEADERS[section]:
                    if re.fullmatch(exact_pat, matched_token, re.IGNORECASE):
                        return prefix, section
        return None
