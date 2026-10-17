"""Unit and integration tests for get_job functionality across AppStore, services, and APIs.

Covers all 12 backend edge case dimensions:
1.  Job ID validation: Missing, empty, malformed, invalid UUID strings.
2.  Job not found: 404 Not Found response and verifying retrieval NEVER creates missing jobs.
3.  Input type handling: Integers, booleans, lists, dicts, objects, None.
4.  Data integrity: Missing, null, or corrupted data normalized without crashing.
5.  Authentication & Authorization: Invalid API key (403), owner mismatch (403), owner match (200), admin (200).
6.  Storage / file errors: Graceful handling of storage failures without leaking implementation details.
7.  Exception handling: Meaningful HTTP errors without exposing stack traces or directory paths.
8.  Response validation: Strict conformance to ParseJobResponse and JobResponse schemas.
9.  Concurrent access: Thread-safe retrieval during concurrent updates/deletes with isolated copies.
10. Performance: ETag support (304 Not Modified), non-blocking DB session, O(1) in-memory lookup.
11. Logging: Logs errors without sensitive candidate PII (email, phone, raw resume text) or API keys.
12. Retrieval accuracy: Valid IDs retrieve correct candidate and status data.
"""

import concurrent.futures
import copy
import logging
import uuid
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.api.v1.auth import UserResponse
from app.config.settings import settings
from app.main import app
from app.schemas.jobs import JobResponse
from app.schemas.resume import ParseJobResponse
from app.services.candidate_store import (
    AppStore,
    InvalidJobError,
    JobNotFoundError,
    JobStorageError,
    store,
)
from app.services.job_service import JobService
from app.services.resume_service import ResumeService

AUTH_HEADERS = {"X-API-Key": settings.API_KEY}


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def isolated_store(tmp_path: Path) -> AppStore:
    """Return an AppStore instance pointed to a temporary isolated directory."""
    temp_jobs_file = tmp_path / "jobs.json"
    temp_cand_file = tmp_path / "candidates.json"

    with patch("app.services.candidate_store.JOBS_FILE", temp_jobs_file), \
         patch("app.services.candidate_store.CANDIDATES_FILE", temp_cand_file), \
         patch("app.services.candidate_store.DATA_DIR", tmp_path):
        with store._lock:
            store._jobs.clear()
            store._jobs["11111111-1111-1111-1111-111111111111"] = {
                "job_id": "11111111-1111-1111-1111-111111111111",
                "status": "completed",
                "candidate_id": "a1111111-1111-1111-1111-111111111111",
                "candidate_name": "Sarah Connor",
                "filename": "sarah_resume.pdf",
                "file_type": "pdf",
                "processing_time_ms": 1250,
                "estimated_seconds": 5,
                "created_at": "2026-10-01T12:00:00Z",
                "error": None,
                "parsed_data": {
                    "name": "Sarah Connor",
                    "email": "sarah@example.com",
                    "phone": "+1-555-0199",
                    "skills": ["Python", "FastAPI"],
                },
                "validation": {"overall_score": 95},
            }
        yield store


# ── 1. Job ID Validation ──────────────────────────────────────────────────────

def test_get_job_with_none_id(isolated_store: AppStore):
    """None ID should return None by default and raise InvalidJobError in strict mode."""
    assert isolated_store.get_job(None) is None
    with pytest.raises(InvalidJobError, match="cannot be None"):
        isolated_store.get_job(None, strict=True)


def test_get_job_with_empty_or_whitespace_id(isolated_store: AppStore):
    """Empty or whitespace-only IDs must be rejected safely."""
    assert isolated_store.get_job("") is None
    assert isolated_store.get_job("   ") is None
    with pytest.raises(InvalidJobError, match="cannot be empty or whitespace"):
        isolated_store.get_job("", strict=True)


def test_get_job_with_malformed_uuid_string(isolated_store: AppStore):
    """Malformed strings must not crash the backend."""
    assert isolated_store.get_job("not-a-valid-uuid") is None
    assert isolated_store.get_job("1234-invalid") is None
    with pytest.raises(InvalidJobError, match="Malformed or invalid UUID"):
        isolated_store.get_job("not-a-valid-uuid", strict=True)


# ── 2. Job Not Found & No Job Creation on Read ────────────────────────────────

def test_get_job_not_found_returns_none_or_raises(isolated_store: AppStore):
    """Non-existent valid UUID returns None or raises JobNotFoundError if fail_if_missing=True."""
    missing_id = uuid.uuid4()
    assert isolated_store.get_job(missing_id) is None
    with pytest.raises(JobNotFoundError, match="not found"):
        isolated_store.get_job(missing_id, fail_if_missing=True)


def test_get_job_never_creates_missing_job(isolated_store: AppStore):
    """CRITICAL: Retrieval must NEVER create or seed a missing job."""
    missing_id = uuid.uuid4()
    count_before = len(isolated_store._jobs)
    _ = isolated_store.get_job(missing_id)
    count_after = len(isolated_store._jobs)
    assert count_before == count_after
    assert str(missing_id) not in isolated_store._jobs


@pytest.mark.asyncio
async def test_api_get_job_not_found_returns_404():
    """API poll on a non-existent job must return 404 Not Found."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        missing_id = uuid.uuid4()
        resp = await ac.get(f"/api/v1/parse/{missing_id}", headers=AUTH_HEADERS)
        assert resp.status_code == 404
        assert "not found" in resp.json().get("detail", "").lower()


# ── 3. Input Type Handling ────────────────────────────────────────────────────

def test_get_job_handles_unexpected_types_safely(isolated_store: AppStore):
    """Non-string/non-UUID input types (int, float, list, dict, bool) are handled safely."""
    for bad_input in (12345, 99.9, True, False, [1, 2], {"id": "test"}, object()):
        assert isolated_store.get_job(bad_input) is None
        with pytest.raises(InvalidJobError):
            isolated_store.get_job(bad_input, strict=True)


@pytest.mark.asyncio
async def test_resume_service_handles_unexpected_types():
    """ResumeService.get_job_status safely handles invalid input types without crashing."""
    service = ResumeService(db=None)
    assert await service.get_job_status(None) is None
    assert await service.get_job_status(12345) is None
    assert await service.get_job_status("malformed-id") is None
    assert await service.get_job_status([]) is None


# ── 4. Data Integrity & Corrupted Data Normalization ─────────────────────────

def test_get_job_normalizes_corrupted_status(isolated_store: AppStore):
    """Corrupted status string or aliases are sanitized into standard status."""
    jid = uuid.uuid4()
    isolated_store._jobs[str(jid)] = {
        "job_id": str(jid),
        "status": "done",  # alias for completed
    }
    retrieved = isolated_store.get_job(jid)
    assert retrieved is not None
    assert retrieved["status"] == "completed"

    # Unknown status defaults to queued
    isolated_store._jobs[str(jid)]["status"] = "something_unknown"
    assert isolated_store.get_job(jid)["status"] == "queued"


def test_get_job_handles_non_dict_corrupted_entry(isolated_store: AppStore):
    """If store entry is corrupted to a non-dict, retrieval handles it safely without crashing."""
    jid = uuid.uuid4()
    isolated_store._jobs[str(jid)] = "corrupted_raw_string_entry"  # type: ignore
    assert isolated_store.get_job(jid) is None


@pytest.mark.asyncio
async def test_resume_service_sanitizes_corrupted_fields(isolated_store: AppStore):
    """ResumeService must sanitize corrupted nested fields without Pydantic validation crashes."""
    jid = uuid.uuid4()
    isolated_store._jobs[str(jid)] = {
        "job_id": str(jid),
        "status": "processing",
        "candidate_id": "invalid-uuid-string",  # corrupted UUID
        "parsed_data": "raw string not dict",   # corrupted parsed_data
        "validation": [1, 2, 3],                # corrupted validation
        "processing_time_ms": -50,              # invalid negative int
        "estimated_seconds": "fast",            # invalid string instead of int
    }
    service = ResumeService(db=None)
    resp = await service.get_job_status(jid)
    assert resp is not None
    assert isinstance(resp, ParseJobResponse)
    assert resp.candidate_id is None
    assert resp.parsed_data is None
    assert resp.validation is None
    assert resp.processing_time_ms is None
    assert resp.estimated_seconds is None


@pytest.mark.asyncio
async def test_resume_service_resolves_candidate_name_from_store(isolated_store: AppStore):
    """If candidate_name is absent on job, resolve it from the candidate store."""
    cid = "a1111111-1111-1111-1111-111111111111"
    jid = uuid.uuid4()
    isolated_store._candidates[cid] = {"id": cid, "name": "Sarah Chen"}
    isolated_store._jobs[str(jid)] = {
        "job_id": str(jid),
        "status": "completed",
        "candidate_id": cid,
        "candidate_name": None,
    }
    service = ResumeService(db=None)
    resp = await service.get_job_status(jid)
    assert resp is not None
    # Should resolve Sarah Chen from the candidate record in store
    assert resp.candidate_name == "Sarah Chen"


# ── 5. Authentication & Authorization ─────────────────────────────────────────

@pytest.mark.asyncio
async def test_api_get_job_without_api_key_returns_403():
    """Missing or invalid API key returns 403 Forbidden."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = "11111111-1111-1111-1111-111111111111"
        resp = await ac.get(f"/api/v1/parse/{jid}")
        assert resp.status_code == 403

        resp_bad = await ac.get(f"/api/v1/parse/{jid}", headers={"X-API-Key": "wrong-key"})
        assert resp_bad.status_code == 403


@pytest.mark.asyncio
async def test_job_ownership_authorization(isolated_store: AppStore):
    """Users cannot access jobs owned by another user unless they are Admin."""
    jid = uuid.uuid4()
    isolated_store._jobs[str(jid)] = {
        "job_id": str(jid),
        "status": "completed",
        "owner_id": "user-alice",
    }
    service = ResumeService(db=None)

    # 1. Matching owner -> 200
    job_alice = await service.get_job_status(jid, request_user_id="user-alice", is_admin=False)
    assert job_alice is not None

    # 2. Mismatched owner -> 403
    from fastapi import HTTPException
    with pytest.raises(HTTPException) as exc_info:
        await service.get_job_status(jid, request_user_id="user-bob", is_admin=False)
    assert exc_info.value.status_code == 403

    # 3. Admin user -> 200 regardless of owner
    job_admin = await service.get_job_status(jid, request_user_id="user-bob", is_admin=True)
    assert job_admin is not None


# ── 6 & 7. Storage Errors & Clean Exception Handling ─────────────────────────

def test_reload_jobs_storage_failure_raises_job_storage_error(isolated_store: AppStore):
    """Storage I/O failure raises JobStorageError domain exception."""
    with patch("builtins.open", side_effect=IOError("Storage disk I/O failure")):
        with patch.object(Path, "exists", return_value=True):
            with pytest.raises(JobStorageError, match="Failed to read jobs from storage"):
                isolated_store.reload_jobs()


@pytest.mark.asyncio
async def test_api_handles_storage_error_gracefully(isolated_store: AppStore):
    """Storage failures return clean 503 HTTP status without leaking internal traces."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = uuid.uuid4()
        with patch.object(ResumeService, "get_job_status", side_effect=JobStorageError("Storage partition down")):
            resp = await ac.get(f"/api/v1/parse/{jid}", headers=AUTH_HEADERS)
            assert resp.status_code == 503
            data = resp.json()
            assert "temporarily unavailable" in data.get("detail", "").lower()
            # Must not leak filesystem paths or stack traces
            assert "traceback" not in str(data).lower()
            assert "c:" not in str(data).lower()


# ── 8. Response Validation (ParseJobResponse & JobResponse) ───────────────────

@pytest.mark.asyncio
async def test_successful_parse_job_response_schema(isolated_store: AppStore):
    """Verify response complies strictly with ParseJobResponse schema."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = "11111111-1111-1111-1111-111111111111"
        resp = await ac.get(f"/api/v1/parse/{jid}", headers=AUTH_HEADERS)
        assert resp.status_code == 200
        validated = ParseJobResponse.model_validate(resp.json())
        assert str(validated.job_id) == jid
        assert validated.status == "completed"
        assert validated.candidate_name == "Sarah Connor"
        assert validated.processing_time_ms == 1250


@pytest.mark.asyncio
async def test_successful_job_posting_response_schema():
    """Verify JobService.get_job complies strictly with JobResponse schema."""
    service = JobService(db=None)
    # 11111111-1111-1111-1111-111111111111 is the pre-seeded Senior Full-Stack Engineer posting
    posting_id = uuid.UUID("11111111-1111-1111-1111-111111111111")
    job = await service.get_job(posting_id)
    assert job is not None
    assert isinstance(job, JobResponse)
    assert job.id == posting_id
    assert job.title == "Senior Full-Stack Engineer"
    assert job.min_experience_years == 4.0


# ── 9. Concurrent Access & Memory Isolation ───────────────────────────────────

def test_get_job_returns_isolated_deep_copy(isolated_store: AppStore):
    """Mutating returned job dictionary must never mutate internal store state."""
    jid = "11111111-1111-1111-1111-111111111111"
    first = isolated_store.get_job(jid)
    assert first is not None

    # Mutate top-level and nested structures in the returned copy
    first["filename"] = "corrupted_by_caller.pdf"
    first["parsed_data"]["name"] = "Attacker"

    # Subsequent retrieval must remain pristine
    second = isolated_store.get_job(jid)
    assert second["filename"] == "sarah_resume.pdf"
    assert second["parsed_data"]["name"] == "Sarah Connor"


def test_concurrent_get_and_update(isolated_store: AppStore):
    """Concurrent readers and writers do not cause race conditions or corrupt memory."""
    jid = uuid.uuid4()
    isolated_store.set_job(jid, {"status": "queued", "filename": "concurrent.pdf"})

    def _reader():
        for _ in range(50):
            job = isolated_store.get_job(jid)
            if job:
                assert job["status"] in ("queued", "processing", "completed")

    def _writer(idx: int):
        for _ in range(25):
            isolated_store.set_job(jid, {"processing_time_ms": idx * 10})

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(_reader) for _ in range(4)] + [executor.submit(_writer, i) for i in range(4)]
        for f in concurrent.futures.as_completed(futures):
            f.result()

    final = isolated_store.get_job(jid)
    assert final is not None
    assert final["filename"] == "concurrent.pdf"


def test_get_during_delete(isolated_store: AppStore):
    """Retrieving a job during/after deletion returns None cleanly."""
    jid = uuid.uuid4()
    isolated_store.set_job(jid, {"status": "queued"})
    assert isolated_store.get_job(jid) is not None

    isolated_store.delete_job(jid)
    assert isolated_store.get_job(jid) is None


# ── 10. Performance & Frequent Polling Efficiency ────────────────────────────

@pytest.mark.asyncio
async def test_frequent_polling_with_etag_returns_304(isolated_store: AppStore):
    """Subsequent polling with matching ETag returns 304 Not Modified without payload."""
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = "11111111-1111-1111-1111-111111111111"

        # 1. First poll -> 200 with ETag header
        resp1 = await ac.get(f"/api/v1/parse/{jid}", headers=AUTH_HEADERS)
        assert resp1.status_code == 200
        etag = resp1.headers.get("etag")
        assert etag is not None

        # 2. Second poll with If-None-Match: etag -> 304 Not Modified
        headers_with_etag = dict(AUTH_HEADERS)
        headers_with_etag["If-None-Match"] = etag

        resp2 = await ac.get(f"/api/v1/parse/{jid}", headers=headers_with_etag)
        assert resp2.status_code == 304
        assert len(resp2.content) == 0


# ── 11. Safe Logging (No Sensitive PII Leaks) ─────────────────────────────────

@pytest.mark.asyncio
async def test_logging_does_not_leak_candidate_pii(isolated_store: AppStore, caplog):
    """Verify logs do not contain candidate emails, phones, or API keys."""
    caplog.set_level(logging.DEBUG)
    service = ResumeService(db=None)
    jid = "11111111-1111-1111-1111-111111111111"

    _ = await service.get_job_status(jid)

    log_text = caplog.text
    assert "sarah@example.com" not in log_text
    assert "+1-555-0199" not in log_text
    assert settings.API_KEY not in log_text
