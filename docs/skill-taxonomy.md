# Skill Taxonomy & Knowledge Graph

## Architecture & Hierarchy

The taxonomy follows a standardized 3-level hierarchy aligned with European ESCO and US O*NET frameworks:

```
Level 0: Domain          (e.g., "Software Engineering", "Cloud & DevOps", "Data Science & AI")
Level 1: Subdomain       (e.g., "Backend Development", "Generative AI & LLMs", "Containers & Orchestration")
Level 2: Skill Node      (e.g., "Python", "FastAPI", "Kubernetes", "LangChain")
```

### Node Schema
Each canonical skill node in the knowledge graph contains:
- `id`: Stable UUID
- `name`: Official canonical name (e.g. "Kubernetes")
- `taxonomy_id`: Standard classification identifier (e.g. `esco:S0031`)
- `domain`: Level-0 domain
- `category`: Level-1 subdomain
- `aliases`: Curated list of synonyms, acronyms, and variants (e.g. `["k8s", "kube", "kubernetes cluster"]`)
- `description`: 1-sentence technical definition of competency

---

## Domains & Subdomains

| Domain | Key Subdomains | Sample Canonical Skills |
|--------|----------------|--------------------------|
| **Software Engineering** | Backend, Frontend, Mobile, Distributed Systems | Python, Java, Go, Rust, FastAPI, React, Next.js, Flutter, gRPC, Kafka |
| **Cloud & DevOps** | Cloud Platforms, Containers, IaC, CI/CD, Observability | AWS, Azure, GCP, Docker, Kubernetes, Terraform, GitHub Actions, Prometheus |
| **Data Science & AI** | ML/DL, Generative AI & LLMs, Data Engineering, Analytics | PyTorch, TensorFlow, LangChain, RAG, Spark, Airflow, dbt, SQL, Snowflake |
| **Databases & Storage** | Relational, NoSQL, Cache, Search & Vector DBs | PostgreSQL, MySQL, MongoDB, DynamoDB, Redis, Elasticsearch, ChromaDB |
| **Cybersecurity & Identity** | AppSec, IAM, Security Engineering | OWASP, Penetration Testing, OAuth 2.0, OpenID Connect, JWT |
| **Architecture & QA** | System Design, Testing & QA, Methodologies | System Design, DDD, Event-Driven Architecture, PyTest, Jest, Git, Agile |

---

## Normalization & Matching Pipeline

When candidate resumes or job postings are ingested, raw skill phrases are matched in order:

1. **Exact Canonical Match**: Case-insensitive match on canonical names (confidence = 1.0).
2. **Alias Dictionary Lookup**: Fast hash lookup against 230+ pre-indexed aliases (confidence = 0.98).
3. **Fuzzy Token Ratio**: RapidFuzz token sort ratio (threshold ≥ 75, confidence = 0.75 - 0.95).
4. **Vector Embedding Cosine Similarity**: Sentence-transformer dense vector search (threshold > 0.85).
5. **Emerging Skill Interception**: Terms below confidence threshold are flagged into the staging queue.

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/v1/skills` | List canonical skills with pagination, search, domain & category filtering |
| `GET` | `/api/v1/skills/hierarchy` | Full 3-level nested hierarchy tree (Domain → Subdomain → Skills) |
| `GET` | `/api/v1/skills/stats` | High-level metrics: total skills, domains, categories, aliases, ESCO coverage % |
| `POST` | `/api/v1/skills/match` | Real-time normalization sandbox (strategy, canonical node, confidence score) |
| `GET` | `/api/v1/skills/emerging` | Staged queue of unmapped/emerging competencies from resume parser |
| `POST` | `/api/v1/skills/emerging/approve` | Promote an emerging skill into active canonical taxonomy |
| `GET` | `/api/v1/skills/{skill_id}` | Retrieve individual skill node details and taxonomy metadata |

---

## Data Files

| File | Description |
|------|-------------|
| `data/taxonomy/skills.json` | 96+ canonical skill nodes with ESCO IDs and aliases |
| `data/taxonomy/skill_hierarchy.json` | 3-level domain and subdomain graph edge structure |

---

## Seeding Database

```bash
python backend/scripts/seed_skills.py
```
