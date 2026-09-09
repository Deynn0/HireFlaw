"""Resume Quality & ATS Validation Service.

Performs deterministic audit checks on resume structure, contact information,
draft markers, formatting anomalies, and content repetition to provide a comprehensive
validation report with quality scores, detected issues, and auto-corrections.
"""

import re
from typing import Any, Dict, List, Optional
import structlog

logger = structlog.get_logger(__name__)

DRAFT_PATTERNS = [
    r"\bresume\s*-\s*draft\b",
    r"\bdraft\s+v\d+\b",
    r"\(final\)",
    r"\(final\d+\)",
    r"\bconfidential\b",
    r"\bwork in progress\b",
    r"\bdo not distribute\b",
    r"\btemplate\b",
]

OBFUSCATED_EMAIL_PATTERNS = [
    r"\[at\]",
    r"\(at\)",
    r"\s+at\s+",
    r"\[dot\]",
    r"\(dot\)",
]


class ResumeValidator:
    """Validates resume completeness, formatting health, and ATS readability."""

    @staticmethod
    def audit(
        raw_text: str,
        parsed_resume: Dict[str, Any],
        sections: Optional[Dict[str, str]] = None,
        auto_fixes: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Generate a structured validation audit report."""
        issues: List[Dict[str, Any]] = []
        fixes: List[str] = list(auto_fixes or [])
        score = 100
        sections = sections or {}

        # 1. Check for Draft Markers / Watermarks
        draft_matches = []
        for pattern in DRAFT_PATTERNS:
            found = re.findall(pattern, raw_text, re.IGNORECASE)
            if found:
                draft_matches.extend(found)

        if draft_matches:
            deduction = 15
            score -= deduction
            issues.append({
                "field": "document_header",
                "severity": "warning",
                "code": "DRAFT_LABEL_DETECTED",
                "message": f"Draft or revision label found in resume: '{', '.join(set(draft_matches))}'.",
                "suggestion": "Remove internal draft revision notes before submitting to employers.",
            })

        # 2. Validate Contact Information
        email = (parsed_resume.get("email") or "").strip()
        has_obfuscation = any(re.search(pat, raw_text, re.IGNORECASE) for pat in OBFUSCATED_EMAIL_PATTERNS)
        
        if not email or email == "candidate@example.com":
            score -= 15
            issues.append({
                "field": "email",
                "severity": "critical",
                "code": "MISSING_EMAIL",
                "message": "No standard contact email address could be confirmed.",
                "suggestion": "Include a direct, professional email address (e.g. name@example.com).",
            })
        elif has_obfuscation:
            score -= 5
            issues.append({
                "field": "email",
                "severity": "info",
                "code": "OBFUSCATED_EMAIL_SANITIZED",
                "message": f"Email contained anti-spam obfuscation and was auto-sanitized to '{email}'.",
                "suggestion": "Use standard '@' and '.' characters for reliable automated ATS ingestion.",
            })

        phone = (parsed_resume.get("phone") or "").strip()
        if not phone:
            score -= 5
            issues.append({
                "field": "phone",
                "severity": "info",
                "code": "MISSING_PHONE",
                "message": "No direct telephone number was identified.",
                "suggestion": "Provide a phone number with country or area code for recruiter contact.",
            })

        # Check for malformed URLs
        if re.search(r"linkedin\.com[^\n]+-{2,}", raw_text):
            score -= 5
            issues.append({
                "field": "links",
                "severity": "warning",
                "code": "MALFORMED_PROFILE_URL",
                "message": "LinkedIn or profile link contains trailing hyphens/spaces.",
                "suggestion": "Ensure professional profile URLs are clean and directly clickable.",
            })

        # 3. Check for Merged or Non-Standard Headers
        if re.search(r"GPA:[^\n]+SKILLS", raw_text, re.IGNORECASE) or re.search(r"\b\d\.\d[^\n]*\s+(SKILLS|EXPERIENCE|EDUCATION)\b", raw_text, re.IGNORECASE):
            score -= 10
            issues.append({
                "field": "formatting",
                "severity": "warning",
                "code": "MERGED_SECTION_HEADER",
                "message": "Inline GPA was merged directly with the SKILLS section header on the same line.",
                "suggestion": "Place each section header (e.g., 'EDUCATION', 'SKILLS') on its own separate line.",
            })

        # 4. Validate Experience Section
        experiences = parsed_resume.get("experience") or []
        if not experiences:
            score -= 25
            issues.append({
                "field": "experience",
                "severity": "critical",
                "code": "NO_EXPERIENCE_FOUND",
                "message": "No work history or employment entries were detected.",
                "suggestion": "Add relevant job roles, company names, employment dates, and achievement bullets.",
            })
        else:
            # Check for repetitive descriptions across different roles
            descriptions = [
                re.sub(r"\s+", " ", (e.get("description") or "").lower()).strip()
                for e in experiences
                if len((e.get("description") or "").strip()) > 15
            ]
            if len(descriptions) >= 2 and len(descriptions) != len(set(descriptions)):
                score -= 15
                issues.append({
                    "field": "experience",
                    "severity": "warning",
                    "code": "REPETITIVE_JOB_DESCRIPTIONS",
                    "message": "Identical or copy-pasted responsibility descriptions detected across multiple positions.",
                    "suggestion": "Differentiate bullet points for each role with specific metrics, tools, and outcomes.",
                })

            # Check for missing dates
            missing_dates = [e for e in experiences if not e.get("start_date") or e.get("start_date") == "2021" and not e.get("end_date")]
            if len(missing_dates) == len(experiences):
                score -= 5
                issues.append({
                    "field": "experience",
                    "severity": "info",
                    "code": "IMPRECISE_TIMELINES",
                    "message": "Employment dates appear estimated or missing month/year details.",
                    "suggestion": "Include Month Year (e.g., May 2021 – Present) for accurate tenure calculation.",
                })

        # 5. Validate Skills Section
        skills = parsed_resume.get("skills") or []
        if not skills:
            score -= 15
            issues.append({
                "field": "skills",
                "severity": "critical",
                "code": "NO_SKILLS_FOUND",
                "message": "No technical or core competencies were extracted.",
                "suggestion": "List key technical, functional, and domain skills in a distinct SKILLS section.",
            })
        elif len(skills) < 4:
            score -= 5
            issues.append({
                "field": "skills",
                "severity": "info",
                "code": "FEW_SKILLS_LISTED",
                "message": f"Only {len(skills)} skill(s) detected. Industry recommendation is 8–15 relevant skills.",
                "suggestion": "Highlight more tools, methodologies, frameworks, and programming languages.",
            })

        # Check for informal notations or ellipses in skills
        if re.search(r"\(basic\)|\.{3,}|,\s*,", raw_text):
            score -= 5
            issues.append({
                "field": "skills",
                "severity": "info",
                "code": "INFORMAL_SKILL_NOTATIONS",
                "message": "Informal self-ratings like '(basic)' or trailing ellipses ('.....') detected.",
                "suggestion": "List skills cleanly without informal qualifiers or ellipses for cleaner ATS parsing.",
            })

        # 6. Education Validation
        education = parsed_resume.get("education") or []
        if not education:
            score -= 10
            issues.append({
                "field": "education",
                "severity": "warning",
                "code": "MISSING_EDUCATION",
                "message": "No education degree or institution could be confirmed.",
                "suggestion": "Add degrees, universities, graduation years, or relevant coursework.",
            })

        # Clamp quality score between 15 and 100
        quality_score = max(15, min(100, score))

        # Determine overall validation status
        if quality_score >= 85 and not any(i["severity"] == "critical" for i in issues):
            validation_status = "verified"
        elif any(i["severity"] == "critical" for i in issues) or quality_score < 65:
            validation_status = "needs_review"
        else:
            validation_status = "formatting_warning"

        # Construct actionable recommendations
        recommendations = [issue["suggestion"] for issue in issues if issue.get("suggestion")]
        if not recommendations:
            recommendations.append("Resume layout is well-structured and optimized for automated ATS systems.")

        return {
            "quality_score": quality_score,
            "status": validation_status,
            "passed_checks": max(1, 7 - len([i for i in issues if i["severity"] in ("critical", "warning")])),
            "total_checks": 7,
            "issues": issues,
            "auto_fixes_applied": fixes,
            "recommendations": recommendations[:5],
        }
