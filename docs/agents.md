# Agent Design

## Overview

ResumeParse uses three specialised LangGraph agents coordinated by a central orchestrator.

---

## 1. Parser Agent

**Location**: `backend/app/agents/parser/`

### Responsibility
Convert raw resume bytes into a structured `ParsedResume` object.

### Sub-components

| Module | Purpose |
|--------|---------|
| `pdf_parser.py` | Extract text from PDF using pdfplumber + fallback OCR |
| `docx_parser.py` | Extract text from DOCX via python-docx |
| `text_parser.py` | Normalise plain-text resumes |
| `layout_analyzer.py` | Detect column layouts and reading order |
| `section_detector.py` | Identify resume sections (Experience, Education…) |
| `extraction.py` | LLM-based field extraction from section text |

### Output Schema
```python
ParsedResume(
  name, email, phone, location,
  summary, experience[], education[],
  skills[], certifications[], projects[], publications[]
)
```

---

## 2. Skill Normaliser Agent

**Location**: `backend/app/agents/skill_normalizer/`

### Responsibility
Map raw skill strings from parser output to canonical taxonomy nodes.

### Sub-components

| Module | Purpose |
|--------|---------|
| `synonym_mapper.py` | Exact + fuzzy synonym matching against taxonomy |
| `hierarchy_inference.py` | Infer parent/child skill relationships |
| `proficiency_estimator.py` | Estimate proficiency from context (years, adjectives) |
| `emerging_skill_detector.py` | Flag skills not yet in taxonomy for review |

---

## 3. Matcher Agent

**Location**: `backend/app/agents/matcher/`

### Responsibility
Produce a `MatchResult` score and explanation for a candidate–job pair.

### Sub-components

| Module | Purpose |
|--------|---------|
| `embedding_matcher.py` | Cosine similarity on candidate/job embeddings |
| `weighted_scorer.py` | Combine signals into final score |
| `experience_scorer.py` | Compare years of experience vs. requirements |
| `gap_analyzer.py` | Identify missing required skills |
| `upskilling.py` | Suggest learning paths for skill gaps |

---

## Orchestration

**Location**: `backend/app/orchestration/`

Built with **LangGraph `StateGraph`**:

```
START → parse_resume → normalize_skills → generate_embeddings → persist → END
            ↓ (error)
         fallback → notify_failure → END
```

Key files:
- `graph.py` — graph definition and compilation
- `state.py` — `AgentState` TypedDict
- `nodes.py` — node function implementations
- `routing.py` — conditional edge logic
- `retry.py` — exponential backoff wrapper
- `fallback.py` — graceful degradation strategies
- `observability.py` — LangSmith tracing + structured logging
