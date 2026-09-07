# System Architecture

## Overview

ResumeParse is a **multi-agent AI pipeline** built on LangGraph. It converts unstructured resume files into rich, structured candidate profiles and ranks candidates against job descriptions using semantic embedding-based matching.

---

## High-Level Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client (Browser / API)                   │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS
┌────────────────────────────▼────────────────────────────────────┐
│                         Nginx (Reverse Proxy)                   │
└──────┬──────────────────────────────────────────────┬───────────┘
       │ /api/*                                       │ /
┌──────▼──────────┐                        ┌──────────▼──────────┐
│  FastAPI Backend │                        │  React / Vite UI    │
│  (port 8000)     │                        │  (port 5173)        │
└──────┬──────────┘                        └─────────────────────┘
       │
       ├── Sync requests ──► LangGraph Orchestrator
       │                         │
       │                   ┌─────┼─────────────┐
       │                   ▼     ▼             ▼
       │              Parser  Skill        Matcher
       │              Agent   Normaliser   Agent
       │
       ├── Async jobs ───► Redis Queue ──► Celery Workers
       │
       ├── Structured data ──► PostgreSQL
       └── Vector data ───────► ChromaDB
```

---

## Component Responsibilities

| Component | Technology | Responsibility |
|-----------|-----------|----------------|
| API Gateway | FastAPI + Nginx | Route requests, auth, rate limiting |
| Parser Agent | LangGraph node | Extract fields from raw resume text |
| Skill Normaliser | LangGraph node | Map raw skills → taxonomy |
| Matcher Agent | LangGraph node | Score candidate vs. job |
| Orchestrator | LangGraph `StateGraph` | Coordinate agents, handle retries |
| Task Queue | Celery + Redis | Async batch processing |
| Relational DB | PostgreSQL 16 | Candidates, jobs, matches |
| Vector Store | ChromaDB | Embedding similarity search |
| Embedding Service | sentence-transformers | Generate dense embeddings |

---

## Data Flow — Single Resume Parse

1. Client `POST /api/v1/parse` with resume file
2. FastAPI validates and stores file → `data/resumes/`
3. `ResumeService` enqueues Celery task
4. Worker picks up task → calls `LangGraph` pipeline:
   - **Node 1** `parse_resume`: PDF/DOCX → raw text → structured JSON
   - **Node 2** `normalize_skills`: raw skills → normalised skill nodes
   - **Node 3** `generate_embeddings`: encode candidate profile
   - **Node 4** `persist`: save to PostgreSQL + ChromaDB
5. Webhook fired on completion
6. Client polls `GET /api/v1/parse/{job_id}` or receives webhook

---

## Scalability Considerations

- **Horizontal scaling**: Celery workers are stateless; scale by adding replicas
- **Connection pooling**: asyncpg pool (size 10, overflow 20)
- **Vector index**: ChromaDB HNSW index for sub-millisecond ANN search
- **Caching**: Redis cache for taxonomy lookups and frequent embedding queries
