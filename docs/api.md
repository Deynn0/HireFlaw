# API Reference

Base URL: `http://localhost:8000/api/v1`

All requests must include the header:
```
X-API-Key: <your-api-key>
```

---

## Parse

### `POST /parse`
Upload a single resume for parsing.

**Request** — `multipart/form-data`

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `file` | `File` | ✅ | PDF, DOCX, or TXT |
| `webhook_url` | `string` | ❌ | Callback URL on completion |
| `priority` | `int` | ❌ | Queue priority 1–10 (default 5) |

**Response** `202 Accepted`
```json
{
  "job_id": "uuid",
  "status": "queued",
  "estimated_seconds": 15
}
```

### `GET /parse/{job_id}`
Poll processing status.

**Response** `200 OK`
```json
{
  "job_id": "uuid",
  "status": "completed",
  "candidate_id": "uuid",
  "processing_time_ms": 3240
}
```

---

## Batch

### `POST /batch`
Submit multiple resumes for bulk processing.

**Request** — `multipart/form-data`
- `files[]`: array of resume files
- `webhook_url` (optional)

**Response** `202 Accepted`
```json
{
  "batch_id": "uuid",
  "file_count": 50,
  "status": "queued"
}
```

### `GET /batch/{batch_id}`
Get batch progress.

---

## Candidates

### `GET /candidates`
List all parsed candidates.

Query params: `page`, `page_size`, `search`, `skills[]`

### `GET /candidates/{candidate_id}`
Get full candidate profile.

### `DELETE /candidates/{candidate_id}`
Remove candidate and associated data.

---

## Matching

### `POST /matching/match`
Match a candidate against a job.

**Request Body**
```json
{
  "candidate_id": "uuid",
  "job_id": "uuid",
  "weights": {
    "skills": 0.5,
    "experience": 0.3,
    "education": 0.2
  }
}
```

### `POST /matching/rank`
Rank multiple candidates for a job.

---

## Skills

### `GET /skills`
List skill taxonomy entries.

### `GET /skills/{skill_id}`
Get skill details including aliases and hierarchy.

---

## Jobs

### `POST /jobs`
Create a job description for matching.

### `GET /jobs`
List all job descriptions.

---

## Health

### `GET /health`
Service health check.

```json
{
  "status": "healthy",
  "db": "ok",
  "redis": "ok",
  "chroma": "ok",
  "version": "1.0.0"
}
```
