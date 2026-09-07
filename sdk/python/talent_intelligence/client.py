"""Python SDK client for the ResumeParse API."""

import httpx
from typing import Optional


class ResumeParsClient:
    def __init__(self, api_key: str, base_url: str = "http://localhost:8000/api/v1") -> None:
        self._base_url = base_url.rstrip("/")
        self._headers = {"X-API-Key": api_key}

    def parse(self, file, webhook_url: Optional[str] = None):
        with httpx.Client() as client:
            files = {"file": file}
            data = {"webhook_url": webhook_url} if webhook_url else {}
            r = client.post(f"{self._base_url}/parse", files=files, data=data, headers=self._headers, timeout=60)
            r.raise_for_status()
            return r.json()

    def get_candidate(self, candidate_id: str):
        with httpx.Client() as client:
            r = client.get(f"{self._base_url}/candidates/{candidate_id}", headers=self._headers)
            r.raise_for_status()
            return r.json()

    def match(self, candidate_id: str, job_id: str, weights: dict = None):
        payload = {"candidate_id": candidate_id, "job_id": job_id}
        if weights:
            payload["weights"] = weights
        with httpx.Client() as client:
            r = client.post(f"{self._base_url}/matching/match", json=payload, headers=self._headers)
            r.raise_for_status()
            return r.json()
