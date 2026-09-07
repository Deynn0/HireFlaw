# Matching Algorithm

## Overview

The matching pipeline combines **semantic embedding similarity**, **structured skill overlap**, and **experience scoring** into a single weighted score in the range [0, 1].

---

## Score Composition

```
overall_score = w_skill * skill_score
              + w_experience * experience_score
              + w_education * education_score
              + w_semantic * semantic_score
```

Default weights (configurable per request):

| Component | Default Weight |
|-----------|---------------|
| Skill match | 0.50 |
| Experience | 0.25 |
| Education | 0.10 |
| Semantic similarity | 0.15 |

---

## 1. Skill Score

For each required skill `r` in the job:

```
skill_match(r) = max(
    cosine_similarity(embed(r), embed(c_i))   for c_i in candidate_skills
)

skill_score = sum(w_r * skill_match(r)) / sum(w_r)
```

Where `w_r` = `required` → 1.0, `preferred` → 0.5, `nice_to_have` → 0.25.

---

## 2. Experience Score

```python
ratio = candidate_years / job_min_years
experience_score = min(1.0, ratio)           # capped at 1.0
# Penalty for severe over-qualification
if ratio > 3:
    experience_score *= 0.9
```

---

## 3. Education Score

Degree level mapping:

| Degree | Score |
|--------|-------|
| PhD | 1.0 |
| Master's | 0.85 |
| Bachelor's | 0.70 |
| Associate | 0.50 |
| High School | 0.30 |
| None | 0.10 |

---

## 4. Semantic Score

1. Encode full candidate profile text → `v_candidate` (384-dim)
2. Encode job description → `v_job` (384-dim)
3. `semantic_score = cosine_similarity(v_candidate, v_job)`

---

## Gap Analysis

For required skills not matched above the `gap_threshold` (default 0.70):

```python
gaps = [
  {
    "skill": r,
    "match_score": best_match,
    "suggested_resources": upskilling.get_resources(r)
  }
  for r, best_match in matches.items()
  if best_match < gap_threshold
]
```
