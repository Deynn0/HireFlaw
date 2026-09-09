# ResumeParse — AI-Powered Talent Intelligence Platform

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104+-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB.svg)](https://react.dev/)

**ResumeParse** is a production-grade, multi-agent AI system for resume parsing, skill normalization, and candidate-job matching. It ingests raw resumes (PDF / DOCX / plain-text), extracts structured candidate profiles, normalises skills against a curated taxonomy, and ranks candidates against job descriptions using embedding-based semantic matching.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🤖 Multi-Agent Pipeline | LangGraph orchestration with dedicated parser, skill-normaliser, and matcher agents |
| 📄 Universal Parsing | PDF, DOCX, and plain-text with layout-aware section detection |
| 🧠 Skill Taxonomy | ESCO/O*NET-aligned hierarchy with synonym mapping and emerging-skill detection |
| 🔍 Semantic Matching | Sentence-transformer embeddings + weighted multi-factor scoring |
| ⚡ Async Batch Processing | Celery workers with Redis queue for high-throughput batch jobs |
| 🔌 Webhook Support | Real-time event callbacks on job completion |
| 📊 Evaluation Suite | Field-level F1, NDCG@k, latency benchmarks, and load tests |

---

## 🚀 Quick Start

```bash
# 1. Clone & configure
git clone https://github.com/your-org/resumeParse.git
cd resumeParse
cp .env.example .env          # fill in API keys & DB URLs

# 2. Launch all services
docker-compose up --build

# 3. Seed reference data
make seed

# 4. Open the UI
open http://localhost:5173
```

API docs: `http://localhost:8000/docs`

---

## 🏗️ Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full system diagram.

```
Upload → Parser Agent → Skill Normaliser Agent → Matcher Agent → Response
              ↓                   ↓                     ↓
          PostgreSQL          ChromaDB              PostgreSQL
```

                         ┌─────────────────────┐
                         │   START / Entry     │
                         └──────────┬──────────┘
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │   parse_resume      │
                         │   Parse Resume      │
                         └──────────┬──────────┘
                                    │
                         route_after_parse
                              ┌─────┴─────┐
                              │           │
                         Success       Failure
                              │           │
                              ▼           ▼
                  ┌─────────────────┐  ┌─────────────────┐
                  │ normalize_skills│  │ notify_failure  │
                  │                 │  │                 │
                  └────────┬────────┘  └────────┬────────┘
                           │                    │
                  route_after_normalize        │
                       ┌────┴────┐              │
                       │         │              │
                   Success    Failure           │
                       │         │              │
                       ▼         └──────────────┐│
             ┌─────────────────────┐            ││
             │ generate_embeddings │            ││
             │                     │            ││
             └──────────┬──────────┘            ││
                        │                       ││
                        ▼                       ││
             ┌─────────────────────┐            ││
             │       persist       │            ││
             │   Save to Database  │            ││
             └──────────┬──────────┘            ││
                        │                       ││
                        ▼                       ▼▼
                    ┌───────┐              ┌─────────┐
                    │  END  │              │   END   │
                    └───────┘              └─────────┘

---

## 📁 Repository Layout

```
resumeParse/
├── backend/        FastAPI app + agents + workers
├── frontend/       React + Vite dashboard
├── data/           Sample resumes, job descriptions, taxonomy seeds
├── evaluation/     Offline evaluation scripts
├── sdk/            Python & JavaScript client SDKs
├── infrastructure/ Docker & Nginx configs
└── docs/           Architecture, API reference, and design docs
```

---

## 🛠️ Development

```bash
# Backend (hot-reload)
cd backend && uvicorn app.main:app --reload

# Frontend (Vite HMR)
cd frontend && npm install && npm run dev

# Run tests
make test

# Lint & format
make lint
```

---

## 📖 Documentation

- [Architecture](docs/architecture.md)
- [API Reference](docs/api.md)
- [Agent Design](docs/agents.md)
- [Database Schema](docs/database-schema.md)
- [Matching Algorithm](docs/matching-algorithm.md)
- [Skill Taxonomy](docs/skill-taxonomy.md)
- [Evaluation](docs/evaluation.md)

---

## 📄 License

MIT — see [LICENSE](LICENSE).
