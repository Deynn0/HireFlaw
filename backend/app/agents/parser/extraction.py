"""LLM and rule-based field extraction from structured resume sections."""

import json
import re
from typing import Any

import structlog

from app.services.resume_validator import ResumeValidator

logger = structlog.get_logger(__name__)

EXTRACTION_PROMPT = """
You are an expert resume parser. Given the resume text below, extract the following fields
and return a valid JSON object matching this schema exactly:

{
  "name": string,
  "email": string,
  "phone": string,
  "linkedin": string,
  "location": {"city": string, "country": string, "remote": bool},
  "summary": string,
  "experience": [{"company": string, "title": string, "start_date": string, "end_date": string, "description": string}],
  "education": [{"institution": string, "degree": string, "field": string, "start_year": int, "end_year": int, "gpa": string}],
  "skills": [string],
  "certifications": [{"name": string, "issuer": string, "date": string}],
  "projects": [{"name": string, "description": string, "technologies": [string]}],
  "publications": [{"title": string, "venue": string, "year": int}]
}

Resume text:
{text}
"""

COMMON_SKILLS = [
    "Python", "JavaScript", "TypeScript", "React", "React.js", "Node.js", "SQL",
    "PostgreSQL", "MySQL", "MongoDB", "FastAPI", "Django", "Flask", "Docker",
    "Kubernetes", "AWS", "Azure", "GCP", "Git", "GitHub", "HTML", "HTML5", "CSS",
    "CSS3", "Java", "C++", "C#", "Linux", "REST APIs", "GraphQL", "Redis",
    "Machine Learning", "Deep Learning", "Data Analysis", "Tailwind CSS", "Next.js",
    "Pandas", "NumPy", "Scikit-Learn", "TensorFlow", "PyTorch", "Celery",
    "Agile", "Scrum", "CI/CD", "Jira", "Figma", "Redux", "Express.js",
    "Excel", "Microsoft Excel", "Power BI", "PowerPoint", "Tableau",
    "Financial Modeling", "Reporting", "Reconciliation", "Ad-hoc Analysis",
    "Communication", "Teamwork", "Leadership", "Problem Solving", "Collaboration",
]

DRAFT_LINE_PATTERNS = [
    r"resume\s*-\s*draft",
    r"draft\s*v\d+",
    r"\(final\)",
    r"\(final\d+\)",
    r"work in progress",
    r"confidential",
]

MONTH_NAMES = {
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "september": 9, "oct": 10, "october": 10,
    "nov": 11, "november": 11, "dec": 12, "december": 12
}

MONTH_REGEX = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE_TOKEN = rf"(?:(?:{MONTH_REGEX}\s+)?(?:19|20)\d{{2}}|\d{{1,2}}/(?:19|20)\d{{2}})"
DATE_RANGE_REGEX = rf"({DATE_TOKEN})\s*(?:[-–—~]|to)\s*({DATE_TOKEN}|Present|Current|Ongoing|Now)"


def parse_date_token(token: str, is_end: bool = False) -> tuple[int, int] | None:
    """Parse year and month from a date token string."""
    token = (token or "").strip()
    if not token:
        return None
    if re.search(r"^(?:present|current|ongoing|now)$", token, re.IGNORECASE):
        from datetime import datetime
        now = datetime.now()
        return (now.year, now.month)

    # Check MM/YYYY
    m = re.search(r"(\d{1,2})/((?:19|20)\d{2})", token)
    if m:
        return (int(m.group(2)), int(m.group(1)))

    # Check Month Year
    m = re.search(rf"({MONTH_REGEX})\s+((?:19|20)\d{{2}})", token, re.IGNORECASE)
    if m:
        month_str = m.group(1).lower()
        month = MONTH_NAMES.get(month_str, 1)
        return (int(m.group(2)), month)

    # Check Year only
    m = re.search(r"((?:19|20)\d{2})", token)
    if m:
        year = int(m.group(1))
        month = 12 if is_end else 1
        return (year, month)

    return None


def calculate_years_experience(experiences: list[dict[str, Any]]) -> float:
    """Calculate total years of experience from start and end dates."""
    if not experiences:
        return 0.0
    total_months = 0
    for exp in experiences:
        start_raw = exp.get("start_date", "")
        end_raw = exp.get("end_date", "")
        start = parse_date_token(start_raw, is_end=False)
        end = parse_date_token(end_raw, is_end=True)
        if start and end:
            s_yr, s_mo = start
            e_yr, e_mo = end
            months = (e_yr - s_yr) * 12 + (e_mo - s_mo) + 1
            if months > 0:
                total_months += months
        elif start or end:
            total_months += 6  # Reasonable default estimate if only one boundary given

    return round(total_months / 12.0, 1)


class FieldExtractor:
    def __init__(self, settings: Any) -> None:
        self._api_key = (
            getattr(settings, "OPENAI_API_KEY", "")
            or getattr(settings, "OPEN_API_KEY", "")
            or ""
        )
        self._model = getattr(settings, "OPENAI_MODEL", "gpt-4o")
        self._temperature = getattr(settings, "OPENAI_TEMPERATURE", 0.0)
        self._client = None
        if self._api_key:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(api_key=self._api_key)
            except Exception as e:
                logger.warning("openai_client_init_failed", error=str(e))

    async def extract(self, raw_text: str, sections: dict[str, str]) -> dict[str, Any]:
        if self._client and self._api_key:
            try:
                prompt = EXTRACTION_PROMPT.format(text=raw_text[:12000])
                response = await self._client.chat.completions.create(
                    model=self._model,
                    temperature=self._temperature,
                    response_format={"type": "json_object"},
                    messages=[{"role": "user", "content": prompt}],
                )
                content = response.choices[0].message.content
                if not content:
                    raise ValueError("Empty response from OpenAI")
                parsed: dict[str, Any] = json.loads(content)
                parsed["years_experience"] = calculate_years_experience(parsed.get("experience", []))
                # Audit and validate LLM output
                parsed["validation"] = ResumeValidator.audit(raw_text, parsed, sections)
                return parsed
            except Exception as exc:
                logger.warning("openai_extract_failed_falling_back", error=str(exc))

        return self._heuristic_extract(raw_text, sections)

    def _heuristic_extract(self, raw_text: str, sections: dict[str, str]) -> dict[str, Any]:
        """Robust, resilient rule-based parser that handles dirty, draft, and obfuscated input."""
        auto_fixes: list[str] = []
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]

        # 1. Email extraction (with anti-obfuscation support)
        email = "candidate@example.com"
        email_match = re.search(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", raw_text)
        if email_match:
            email = email_match.group(0).lower()
        else:
            # Check for obfuscated emails like name[at]domain[dot]com or name[at]domain.com
            obf_match = re.search(
                r"([a-zA-Z0-9_.+-]+)\s*(?:\[at\]|\(at\)|\s+at\s+)\s*([a-zA-Z0-9-]+)\s*(?:\[dot\]|\(dot\)|\.|\s+dot\s+)\s*([a-zA-Z]{2,})",
                raw_text,
                re.IGNORECASE,
            )
            if obf_match:
                email = f"{obf_match.group(1)}@{obf_match.group(2)}.{obf_match.group(3)}".lower()
                auto_fixes.append(f"Sanitized obfuscated email address '{obf_match.group(0)}' to '{email}'")

        # 2. Phone extraction
        phone = ""
        phone_match = re.search(
            r"(?:phone\s*:?\s*)?((?:\+\d{1,3}[-.\s]?)?(?:\(?\d{2,5}\)?[-.\s]?)?\d{3,5}[-.\s]?\d{3,5})",
            raw_text,
            re.IGNORECASE,
        )
        if phone_match:
            phone_cand = phone_match.group(1).strip()
            digits = re.sub(r"\D", "", phone_cand)
            if 7 <= len(digits) <= 15:
                phone = phone_cand

        # 3. LinkedIn / Portfolio URL extraction
        linkedin = ""
        li_match = re.search(r"linkedin\.com\s*/\s*(?:in/)?([a-zA-Z0-9_-]+)", raw_text, re.IGNORECASE)
        if li_match:
            clean_handle = li_match.group(1).strip("- /")
            linkedin = f"https://linkedin.com/in/{clean_handle}"
            if "-" in li_match.group(1) and li_match.group(1).endswith("-"):
                auto_fixes.append(f"Cleaned malformed trailing hyphens from LinkedIn URL '{li_match.group(0)}'")

        # 4. Name extraction
        name = "Candidate"
        header_text = sections.get("header", "")
        header_lines = [line.strip() for line in header_text.splitlines() if line.strip()]
        candidate_lines = header_lines if header_lines else lines[:5]

        for line in candidate_lines:
            # Skip draft markings, emails, phones, urls, or special chars
            if any(re.search(pat, line, re.IGNORECASE) for pat in DRAFT_LINE_PATTERNS):
                continue
            if "@" in line or "[at]" in line.lower() or "http" in line.lower() or "|" in line or "phone" in line.lower():
                continue
            if re.search(r"\d", line):
                continue

            words = line.split()
            if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w.isalpha()):
                name = line.strip()
                break

        if name == "Candidate" and email != "candidate@example.com":
            user_part = email.split("@")[0]
            name = " ".join(part.capitalize() for part in re.split(r"[._-]", user_part) if part)

        # 5. Location extraction
        city, country = "Remote", ""
        loc_match = re.search(r"([A-Z][a-zA-Z\s]+),\s*([A-Z]{2}|[A-Z][a-zA-Z]+)", header_text)
        if loc_match:
            city, country = loc_match.group(1).strip(), loc_match.group(2).strip()

        # 6. Skills extraction (clean category prefixes, informal ratings, trailing dots)
        found_skills: list[str] = []
        raw_skills_sec = sections.get("skills", "")
        boilerplate_skill_words = {"references", "upon request", "available upon request", "curriculum vitae", "page"}
        if raw_skills_sec:
            cleaned_sec = re.sub(r"\([^)]*\)", "", raw_skills_sec)
            cleaned_sec = re.sub(r"\.{2,}", "", cleaned_sec)
            for line in cleaned_sec.splitlines():
                line = line.strip()
                if not line:
                    continue
                # If line has a category prefix like "Programming: Java, Python", strip the prefix
                if ":" in line:
                    parts = line.split(":", 1)
                    if len(parts[0].split()) <= 4:
                        line = parts[1].strip()
                tokens = re.split(r"[,•|;·]+", line)
                for t in tokens:
                    cleaned = t.strip().strip("•-* .")
                    if (
                        2 <= len(cleaned) <= 35
                        and not cleaned.lower().startswith("skill")
                        and not any(b in cleaned.lower() for b in boilerplate_skill_words)
                    ):
                        display_skill = cleaned.title() if cleaned.islower() else cleaned
                        if display_skill not in found_skills:
                            found_skills.append(display_skill)
            if "(basic)" in raw_skills_sec or "....." in raw_skills_sec:
                auto_fixes.append("Cleaned informal skill ratings like '(basic)' and trailing ellipses")

        # Scan text for common tech / business skills
        for skill in COMMON_SKILLS:
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, raw_text, re.IGNORECASE):
                if not any(s.lower() == skill.lower() for s in found_skills):
                    found_skills.append(skill)

        if not found_skills:
            found_skills = ["Communication", "Problem Solving", "Teamwork"]

        # 7. Experience extraction (with robust date range and company/title parsing)
        exp_list: list[dict[str, Any]] = []
        exp_sec = sections.get("experience", "")
        if exp_sec:
            exp_lines = [line.strip() for line in exp_sec.splitlines() if line.strip()]
            current_job: dict[str, Any] | None = None
            prev_line: str | None = None

            for line in exp_lines:
                date_match = re.search(DATE_RANGE_REGEX, line, re.IGNORECASE)
                if date_match:
                    if current_job:
                        exp_list.append(current_job)

                    start_date = date_match.group(1).strip()
                    end_date = date_match.group(2).strip().capitalize()
                    prefix = line[:date_match.start()].strip().rstrip("-–—, [|")

                    title = "Software Engineer"
                    company = "Company"
                    split_parts = re.split(r"\s+[-–—]\s+|\s*,\s+|\s+--\s+|\s+at\s+", prefix)
                    clean_parts = [p.strip() for p in split_parts if p.strip()]
                    if len(clean_parts) >= 2:
                        title = clean_parts[0]
                        company = clean_parts[1]
                    elif len(clean_parts) == 1:
                        title = clean_parts[0]
                        if prev_line and not any(pat in prev_line.lower() for pat in ["http", "github", "preview"]):
                            comp_parts = re.split(r"\s+[-–—]\s+|\s*,\s+", prev_line)
                            company = comp_parts[0].strip()
                    elif prev_line:
                        comp_parts = re.split(r"\s+[-–—]\s+|\s*,\s+", prev_line)
                        company = comp_parts[0].strip()

                    current_job = {
                        "company": company,
                        "title": title,
                        "start_date": start_date,
                        "end_date": end_date,
                        "description": "",
                    }
                    prev_line = None
                elif current_job:
                    if re.search(r"^(?:github\s*link|preview|http)", line, re.IGNORECASE):
                        continue
                    bullet = line.lstrip("-•* ").strip()
                    if bullet:
                        if current_job["description"]:
                            current_job["description"] += f"\n- {bullet}"
                        else:
                            current_job["description"] = f"- {bullet}"
                else:
                    prev_line = line

            if current_job:
                exp_list.append(current_job)

        # 8. Education extraction
        edu_list: list[dict[str, Any]] = []
        edu_sec = sections.get("education", "")
        gpa = None
        if edu_sec:
            gpa_match = re.search(r"(?:C?GPA|Grade|Score)\s*:?\s*(\d(?:\.\d+)?(?:\s*/\s*\d(?:\.\d+)?)?)", edu_sec, re.IGNORECASE)
            if gpa_match:
                gpa = gpa_match.group(1).strip()

            edu_clean = re.sub(r"(?:C?GPA|Grade|Score):?[^\n]+", "", edu_sec, flags=re.IGNORECASE).strip()
            date_matches = re.findall(r"(?:19|20)\d{2}", edu_clean)
            start_yr = int(date_matches[0]) if len(date_matches) >= 2 else (int(date_matches[0]) - 4 if date_matches else 2020)
            end_yr = int(date_matches[1]) if len(date_matches) >= 2 else (int(date_matches[0]) if date_matches else 2024)

            degree = "Bachelor's Degree"
            field = "Information Technology"
            institution = "University"

            deg_match = re.search(r"\b(B\.?E\.?|B\.?Tech\.?|B\.?S\.?|Bachelor[^,\n]*|M\.?Tech\.?|M\.?S\.?|Master[^,\n]*|MBA|MCA|BCA)\b(?:\s+(?:in|of)\s+([^,\n–—]+))?", edu_clean, re.IGNORECASE)
            if deg_match:
                degree = deg_match.group(1).strip(" ,")
                if deg_match.group(2):
                    field = deg_match.group(2).strip(" ,")
                elif "information technology" in edu_clean.lower():
                    field = "Information Technology"
                elif "computer" in edu_clean.lower():
                    field = "Computer Science"
                elif "economic" in edu_clean.lower():
                    field = "Economics"

            for line in edu_clean.splitlines():
                if re.search(r"(?:Institute|University|College|School|Academy)", line, re.IGNORECASE):
                    institution = re.split(r"[-–—,]|(?:\s+—\s+)", line)[0].strip()
                    break

            edu_list.append({
                "institution": institution,
                "degree": degree,
                "field": field,
                "start_year": start_yr,
                "end_year": end_yr,
                "gpa": gpa,
            })

        # 9. Projects extraction
        proj_list: list[dict[str, Any]] = []
        proj_sec = sections.get("projects", "")
        if proj_sec:
            lines = [line.strip() for line in proj_sec.splitlines() if line.strip()]
            curr_proj: dict[str, Any] | None = None
            for line in lines:
                if ("—" in line or " - " in line or " – " in line) and not line.startswith(("-", "•", "*")):
                    parts = re.split(r"\s+[-–—]\s+", line)
                    if 1 <= len(parts[0].split()) <= 8 and not re.search(r"^(github|preview|link|http)", parts[0], re.IGNORECASE):
                        if curr_proj:
                            proj_list.append(curr_proj)
                        curr_proj = {
                            "name": parts[0].strip(),
                            "description": "",
                            "technologies": []
                        }
                        continue
                if curr_proj:
                    if re.search(r"^(?:github\s*link|preview|http)", line, re.IGNORECASE):
                        continue
                    bullet = line.lstrip("-•* ").strip()
                    if bullet:
                        if curr_proj["description"]:
                            curr_proj["description"] += f" {bullet}"
                        else:
                            curr_proj["description"] = bullet
                        for s in found_skills:
                            if re.search(r"\b" + re.escape(s) + r"\b", bullet, re.IGNORECASE):
                                if s not in curr_proj["technologies"]:
                                    curr_proj["technologies"].append(s)
            if curr_proj:
                proj_list.append(curr_proj)

        # 10. Summary extraction (synthesize high-quality dynamic profile if missing)
        summary = sections.get("summary", "")
        if not summary:
            if exp_list:
                top_role = exp_list[0].get("title", "Software Engineer")
            elif edu_list and edu_list[0].get("field"):
                top_role = f"{edu_list[0]['field']} Engineer"
            else:
                top_role = "Software Developer"
            top_skills = ", ".join(found_skills[:4])
            summary = (
                f"Results-driven {top_role} with proven expertise in {top_skills}. "
                f"Demonstrated track record of delivering scalable applications, clean frontend interfaces, and reliable backend systems."
            )

        years_exp = calculate_years_experience(exp_list)

        parsed_data = {
            "name": name,
            "email": email,
            "phone": phone,
            "linkedin": linkedin,
            "location": {"city": city, "country": country, "remote": True},
            "summary": summary,
            "years_experience": years_exp,
            "experience": exp_list,
            "education": edu_list,
            "skills": found_skills[:20],
            "certifications": [],
            "projects": proj_list,
            "publications": [],
        }

        # 11. Audit & Validate the Extracted Resume
        validation_report = ResumeValidator.audit(raw_text, parsed_data, sections, auto_fixes)
        parsed_data["validation"] = validation_report

        return parsed_data
