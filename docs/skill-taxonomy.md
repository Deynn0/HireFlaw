# Skill Taxonomy

## Structure

The taxonomy follows a 3-level hierarchy aligned with ESCO and O*NET:

```
Level 0: Domain          (e.g., "Software Engineering")
Level 1: Subdomain       (e.g., "Backend Development")
Level 2: Skill           (e.g., "Python", "FastAPI", "asyncio")
```

Each skill node contains:
- `id`: UUID
- `name`: Canonical name
- `taxonomy_id`: External ID (ESCO URI or O*NET code)
- `aliases`: List of known synonyms
- `parent_id`: Reference to parent node
- `embedding`: Dense vector representation

---

## Synonym Mapping

Matching strategy (in order):

1. **Exact match** on canonical name (case-insensitive)
2. **Alias lookup** in `aliases[]`
3. **Fuzzy match** (Levenshtein distance ≤ 2)
4. **Embedding similarity** (cosine > 0.85)
5. **LLM disambiguation** for ambiguous cases

---

## Emerging Skill Detection

Skills that cannot be matched to any taxonomy node at confidence > 0.70 are flagged as **emerging skills**:

- Stored in a staging table for human review
- Auto-promoted after 50+ candidate occurrences
- Sent to `emerging_skill_detector.py` for periodic batch promotion

---

## Data Files

| File | Description |
|------|-------------|
| `data/taxonomy/skills.json` | Flat list of all skill nodes |
| `data/taxonomy/skill_hierarchy.json` | Parent-child edge list |

---

## Seeding

```bash
make seed   # runs scripts/seed_skills.py
```
