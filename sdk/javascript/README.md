# ResumeParse JavaScript SDK

## Installation

```bash
npm install @resumeparse/sdk
```

## Quick Start

```js
import { ResumeParsClient } from "@resumeparse/sdk";

const client = new ResumeParsClient({
  apiKey: "your-api-key",
  baseUrl: "http://localhost:8000/api/v1",
});

// Parse a resume
const job = await client.parse(fileInput.files[0]);
console.log(job.job_id, job.status);

// Match to a job
const result = await client.match(candidateId, jobId);
console.log(result.overall_score);
```
