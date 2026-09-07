# ResumeParse Python SDK

## Installation

```bash
pip install httpx  # only dependency
```

## Quick Start

```python
from talent_intelligence import ResumeParsClient

client = ResumeParsClient(api_key="your-api-key", base_url="http://localhost:8000/api/v1")

# Parse a resume
with open("resume.pdf", "rb") as f:
    job = client.parse(f)
print(job["job_id"], job["status"])

# Get candidate profile
candidate = client.get_candidate(job["candidate_id"])

# Match to a job
result = client.match(candidate["id"], "job-uuid")
print(result["overall_score"])
```
