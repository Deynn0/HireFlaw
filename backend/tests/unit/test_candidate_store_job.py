"""Unit tests for set_job and job store edge cases in AppStore.

Verifies the 10 critical edge cases:
1. Missing, empty, malformed, or invalid job IDs.
2. Invalid input data (None, non-dict, empty dict handling).
3. Immutable fields protection (job_id, created_at) & rejection of unauthorized fields.
4. Duplicate job creation & create_job vs update_job semantics.
5. Job status validation and invalid status transition prevention.
6. Handling missing jobs during update operations.
7. Concurrent request safety and race condition prevention.
8. File persistence failure handling, atomic operations, and rollback.
9. Field validations (candidate_id, processing_time_ms, estimated_seconds, error, parsed_data).
10. Exception handling, status mapping, and API error responses.
"""

import concurrent.futures
import copy
import json
import os
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.config.settings import settings
from app.main import app
from app.services.candidate_store import (
    AppStore,
    DuplicateJobError,
    InvalidJobError,
    InvalidJobStatusError,
    JobNotFoundError,
    JobPersistenceError,
    store,
)

AUTH_HEADERS = {"X-API-Key": settings.API_KEY}


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def fresh_store(tmp_path: Path) -> AppStore:
    """Return an AppStore instance pointed to a temporary isolated directory."""
    temp_jobs_file = tmp_path / "jobs.json"
    temp_cand_file = tmp_path / "candidates.json"

    with patch("app.services.candidate_store.JOBS_FILE", temp_jobs_file), \
         patch("app.services.candidate_store.CANDIDATES_FILE", temp_cand_file), \
         patch("app.services.candidate_store.DATA_DIR", tmp_path):
        # Reset jobs in singleton for isolation
        with store._lock:
            store._jobs.clear()
            store._jobs["sample-completed-id-1111-1111-111111111111"] = {
                "job_id": "11111111-1111-1111-1111-111111111111",
                "status": "completed",
                "candidate_id": "a1111111-1111-1111-1111-111111111111",
                "candidate_name": "Existing Candidate",
                "filename": "existing.pdf",
                "created_at": "2026-01-01T00:00:00Z",
                "updated_at": "2026-01-01T00:00:00Z",
            }
            store._save_jobs()
        yield store


# ── 1. Job ID Edge Cases ──────────────────────────────────────────────────────

def test_missing_or_none_job_id_raises_invalid_job_error(fresh_store: AppStore):
    with pytest.raises(InvalidJobError, match="job_id cannot be None"):
        fresh_store.set_job(None, {"status": "queued"})  # type: ignore


def test_empty_or_whitespace_job_id_raises_invalid_job_error(fresh_store: AppStore):
    with pytest.raises(InvalidJobError, match="job_id cannot be empty or whitespace"):
        fresh_store.set_job("", {"status": "queued"})

    with pytest.raises(InvalidJobError, match="job_id cannot be empty or whitespace"):
        fresh_store.set_job("   \t\n  ", {"status": "queued"})


def test_malformed_job_id_raises_invalid_job_error(fresh_store: AppStore):
    with pytest.raises(InvalidJobError, match="Malformed or invalid UUID format"):
        fresh_store.set_job("not-a-valid-uuid", {"status": "queued"})

    with pytest.raises(InvalidJobError, match="job_id must be a UUID or string"):
        fresh_store.set_job(123456, {"status": "queued"})  # type: ignore


def test_valid_uuid_object_and_string_are_normalized(fresh_store: AppStore):
    raw_uuid = uuid.uuid4()
    job = fresh_store.set_job(raw_uuid, {"filename": "resume.pdf"})
    assert job["job_id"] == str(raw_uuid).lower()

    # Upper case string UUID gets lowercased
    raw_str_upper = str(uuid.uuid4()).upper()
    job2 = fresh_store.set_job(raw_str_upper, {"filename": "resume2.pdf"})
    assert job2["job_id"] == raw_str_upper.lower()


# ── 2. Invalid Input Data Edge Cases ──────────────────────────────────────────

def test_none_input_data_raises_invalid_job_error(fresh_store: AppStore):
    jid = uuid.uuid4()
    with pytest.raises(InvalidJobError, match="Job data payload cannot be None"):
        fresh_store.set_job(jid, None)  # type: ignore


def test_non_dict_input_data_raises_invalid_job_error(fresh_store: AppStore):
    jid = uuid.uuid4()
    for bad_input in [["status", "queued"], "status=queued", 42]:
        with pytest.raises(InvalidJobError, match="Job data payload must be a dict"):
            fresh_store.set_job(jid, bad_input)  # type: ignore


def test_empty_dict_creates_valid_default_job(fresh_store: AppStore):
    jid = uuid.uuid4()
    job = fresh_store.set_job(jid, {})
    assert job["job_id"] == str(jid)
    assert job["status"] == "queued"
    assert job["estimated_seconds"] == 15
    assert job["created_at"] is not None


def test_empty_dict_update_is_safe_noop(fresh_store: AppStore):
    jid = uuid.uuid4()
    created = fresh_store.set_job(jid, {"filename": "doc.pdf", "status": "queued"})
    updated = fresh_store.set_job(jid, {})
    assert updated["filename"] == "doc.pdf"
    assert updated["status"] == "queued"
    assert updated["job_id"] == str(jid)


# ── 3. Unauthorized Fields & Immutability ─────────────────────────────────────

def test_cannot_mutate_job_id(fresh_store: AppStore):
    jid1 = uuid.uuid4()
    jid2 = uuid.uuid4()
    fresh_store.set_job(jid1, {"filename": "original.pdf"})

    with pytest.raises(InvalidJobError, match="Cannot mutate immutable field 'job_id'"):
        fresh_store.set_job(jid1, {"job_id": str(jid2)})


def test_created_at_is_protected_from_overwrite(fresh_store: AppStore):
    jid = uuid.uuid4()
    job1 = fresh_store.set_job(jid, {"filename": "test.pdf"})
    orig_created_at = job1["created_at"]

    job2 = fresh_store.set_job(jid, {"created_at": "1999-01-01T00:00:00Z"})
    assert job2["created_at"] == orig_created_at


def test_unauthorized_fields_are_rejected(fresh_store: AppStore):
    jid = uuid.uuid4()
    with pytest.raises(InvalidJobError, match="Unauthorized or unexpected field"):
        fresh_store.set_job(jid, {"is_admin": True, "drop_table": "yes"})


# ── 4. Duplicate Job Creation & Creation vs Update Semantics ──────────────────

def test_set_job_defaults_to_upsert(fresh_store: AppStore):
    jid = uuid.uuid4()
    # First call creates
    j1 = fresh_store.set_job(jid, {"status": "queued", "filename": "v1.pdf"})
    assert j1["filename"] == "v1.pdf"

    # Second call updates
    j2 = fresh_store.set_job(jid, {"status": "processing", "filename": "v2.pdf"})
    assert j2["filename"] == "v2.pdf"
    assert j2["status"] == "processing"


def test_create_job_raises_duplicate_job_error_when_exists(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.create_job(jid, {"filename": "first.pdf"})

    with pytest.raises(DuplicateJobError, match="job already exists"):
        fresh_store.create_job(jid, {"filename": "second.pdf"})


def test_fail_if_exists_flag_enforces_unique_creation(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"status": "queued"}, create_if_missing=True, fail_if_exists=True)

    with pytest.raises(DuplicateJobError):
        fresh_store.set_job(jid, {"status": "processing"}, fail_if_exists=True)


# ── 5. Status Validation & State Machine Transitions ─────────────────────────

def test_unrecognized_status_raises_invalid_job_status_error(fresh_store: AppStore):
    jid = uuid.uuid4()
    with pytest.raises(InvalidJobStatusError, match="Invalid job status 'flying'"):
        fresh_store.set_job(jid, {"status": "flying"})


def test_completed_job_cannot_transition_to_queued(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"status": "completed"})

    with pytest.raises(InvalidJobStatusError, match="cannot transition from 'completed' to 'queued'"):
        fresh_store.set_job(jid, {"status": "queued"})


def test_completed_job_cannot_transition_to_processing(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"status": "completed"})

    with pytest.raises(InvalidJobStatusError, match="cannot transition from 'completed' to 'processing'"):
        fresh_store.set_job(jid, {"status": "processing"})


def test_failed_job_cannot_transition_to_queued(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"status": "failed", "error": "Parser crashed"})

    with pytest.raises(InvalidJobStatusError, match="cannot transition from 'failed' to 'queued'"):
        fresh_store.set_job(jid, {"status": "queued"})


def test_valid_lifecycle_transitions_succeed(fresh_store: AppStore):
    jid = uuid.uuid4()
    # queued -> processing -> completed
    j1 = fresh_store.set_job(jid, {"status": "queued"})
    assert j1["status"] == "queued"

    j2 = fresh_store.set_job(jid, {"status": "processing"})
    assert j2["status"] == "processing"

    j3 = fresh_store.set_job(jid, {"status": "completed", "processing_time_ms": 500})
    assert j3["status"] == "completed"

    # Idempotent completed update (e.g. adding validation score)
    j4 = fresh_store.set_job(jid, {"status": "completed", "validation": {"score": 95}})
    assert j4["status"] == "completed"
    assert j4["validation"] == {"score": 95}


def test_done_alias_is_normalized_to_completed(fresh_store: AppStore):
    jid = uuid.uuid4()
    j = fresh_store.set_job(jid, {"status": "done"})
    assert j["status"] == "completed"


# ── 6. Missing Jobs During Update Operations ──────────────────────────────────

def test_update_missing_job_raises_job_not_found_error(fresh_store: AppStore):
    nonexistent = uuid.uuid4()
    with pytest.raises(JobNotFoundError, match="job not found"):
        fresh_store.update_job(nonexistent, {"status": "processing"})

    with pytest.raises(JobNotFoundError, match="job not found"):
        fresh_store.set_job(nonexistent, {"status": "processing"}, create_if_missing=False)



def test_get_job_returns_isolated_copy(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"filename": "safe.pdf", "status": "queued"})

    retrieved = fresh_store.get_job(jid)
    assert retrieved is not None
    # Mutating returned dictionary must not mutate internal store
    retrieved["filename"] = "corrupted_by_caller.pdf"

    retrieved_again = fresh_store.get_job(jid)
    assert retrieved_again["filename"] == "safe.pdf"


def test_delete_job_removes_from_store_atomically(fresh_store: AppStore):
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"filename": "temp.pdf"})
    assert fresh_store.get_job(jid) is not None

    deleted = fresh_store.delete_job(jid)
    assert deleted is True
    assert fresh_store.get_job(jid) is None

    # Deleting already deleted returns False (idempotent)
    assert fresh_store.delete_job(jid) is False


# ── 7. Concurrent Requests & Thread Safety ────────────────────────────────────

def test_concurrent_set_job_updates_are_thread_safe(fresh_store: AppStore):
    """Multiple threads concurrently updating job fields should not corrupt state."""
    jid = uuid.uuid4()
    fresh_store.set_job(jid, {"status": "queued", "estimated_seconds": 100})

    def _worker(thread_idx: int):
        fresh_store.set_job(jid, {
            "candidate_name": f"Candidate-{thread_idx}",
            "processing_time_ms": thread_idx * 10,
        })

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(_worker, i) for i in range(20)]
        for f in concurrent.futures.as_completed(futures):
            f.result()

    final = fresh_store.get_job(jid)
    assert final is not None
    assert final["job_id"] == str(jid)
    assert final["candidate_name"].startswith("Candidate-")
    assert isinstance(final["processing_time_ms"], int)


# ── 8. Persistence Failure Handling & Atomic Rollback ─────────────────────────

def test_persistence_failure_rolls_back_in_memory_state(fresh_store: AppStore):
    jid = uuid.uuid4()

    # 1. New job creation failure -> job not left in memory
    with patch("app.services.candidate_store._atomic_write_json", side_effect=IOError("Disk full")):
        with pytest.raises(JobPersistenceError):
            fresh_store.set_job(jid, {"filename": "new.pdf"})

    assert fresh_store.get_job(jid) is None

    # 2. Existing job update failure -> job rolls back to previous state
    fresh_store.set_job(jid, {"filename": "good.pdf", "status": "queued"})

    with patch("app.services.candidate_store._atomic_write_json", side_effect=IOError("Permission denied")):
        with pytest.raises(JobPersistenceError):
            fresh_store.set_job(jid, {"status": "processing", "filename": "failed_update.pdf"})

    rolled_back = fresh_store.get_job(jid)
    assert rolled_back["status"] == "queued"
    assert rolled_back["filename"] == "good.pdf"


# ── 9. Field Validations ──────────────────────────────────────────────────────

def test_candidate_id_validation(fresh_store: AppStore):
    jid = uuid.uuid4()
    # None is valid
    j1 = fresh_store.set_job(jid, {"candidate_id": None})
    assert j1["candidate_id"] is None

    # Valid UUID object
    cid_uuid = uuid.uuid4()
    j2 = fresh_store.set_job(jid, {"candidate_id": cid_uuid})
    assert j2["candidate_id"] == str(cid_uuid).lower()

    # Valid UUID string
    j3 = fresh_store.set_job(jid, {"candidate_id": str(cid_uuid)})
    assert j3["candidate_id"] == str(cid_uuid).lower()

    # Invalid UUID string
    with pytest.raises(InvalidJobError, match="candidate_id must be a valid UUID"):
        fresh_store.set_job(jid, {"candidate_id": "not-a-valid-uuid"})

    # Non-string, non-UUID type
    with pytest.raises(InvalidJobError, match="candidate_id must be a UUID, string, or None"):
        fresh_store.set_job(jid, {"candidate_id": 12345})  # type: ignore


def test_processing_time_ms_validation(fresh_store: AppStore):
    jid = uuid.uuid4()
    # None is valid
    fresh_store.set_job(jid, {"processing_time_ms": None})

    # Positive integer / float
    j = fresh_store.set_job(jid, {"processing_time_ms": 1500})
    assert j["processing_time_ms"] == 1500

    # Negative integer
    with pytest.raises(InvalidJobError, match="processing_time_ms must be non-negative"):
        fresh_store.set_job(jid, {"processing_time_ms": -50})

    # Boolean rejected
    with pytest.raises(InvalidJobError, match="processing_time_ms cannot be a boolean"):
        fresh_store.set_job(jid, {"processing_time_ms": True})  # type: ignore

    # String rejected
    with pytest.raises(InvalidJobError, match="processing_time_ms must be an integer"):
        fresh_store.set_job(jid, {"processing_time_ms": "fast"})  # type: ignore


def test_estimated_seconds_validation(fresh_store: AppStore):
    jid = uuid.uuid4()
    # Negative number
    with pytest.raises(InvalidJobError, match="estimated_seconds must be non-negative"):
        fresh_store.set_job(jid, {"estimated_seconds": -5})

    # Boolean rejected
    with pytest.raises(InvalidJobError, match="estimated_seconds cannot be a boolean"):
        fresh_store.set_job(jid, {"estimated_seconds": False})  # type: ignore


def test_error_field_validation(fresh_store: AppStore):
    jid = uuid.uuid4()
    # String is valid
    j1 = fresh_store.set_job(jid, {"error": "OCR failed"})
    assert j1["error"] == "OCR failed"

    # Exception object is converted to string
    j2 = fresh_store.set_job(jid, {"error": ValueError("File format not supported")})
    assert j2["error"] == "File format not supported"

    # None is valid
    j3 = fresh_store.set_job(jid, {"error": None})
    assert j3["error"] is None

    # Invalid type
    with pytest.raises(InvalidJobError, match="error must be a string, Exception, or None"):
        fresh_store.set_job(jid, {"error": ["error list"]})  # type: ignore


def test_parsed_data_and_validation_field_types(fresh_store: AppStore):
    jid = uuid.uuid4()
    # Valid dict
    j = fresh_store.set_job(jid, {"parsed_data": {"name": "Alice"}, "validation": {"score": 90}})
    assert j["parsed_data"] == {"name": "Alice"}
    assert j["validation"] == {"score": 90}

    # Non-dict rejected
    with pytest.raises(InvalidJobError, match="parsed_data must be a dictionary or None"):
        fresh_store.set_job(jid, {"parsed_data": "not a dict"})  # type: ignore

    with pytest.raises(InvalidJobError, match="validation must be a dictionary or None"):
        fresh_store.set_job(jid, {"validation": 99})  # type: ignore


# ── 10. API Exception Handling & HTTP Status Responses ────────────────────────

@pytest.mark.asyncio
async def test_api_patch_update_invalid_status_returns_400():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = uuid.uuid4()
        store.set_job(jid, {"status": "completed"})

        # Illegal transition: completed -> queued -> 400 Bad Request
        resp = await ac.patch(
            f"/api/v1/parse/{jid}",
            json={"status": "queued"},
            headers=AUTH_HEADERS,
        )
        assert resp.status_code == 400
        assert "cannot transition from 'completed' to 'queued'" in resp.json()["detail"]


@pytest.mark.asyncio
async def test_api_patch_nonexistent_job_returns_404():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        nonexistent = uuid.uuid4()
        resp = await ac.patch(
            f"/api/v1/parse/{nonexistent}",
            json={"candidate_name": "Ghost"},
            headers=AUTH_HEADERS,
        )
        assert resp.status_code == 404
        assert "not found" in resp.json()["detail"].lower()


@pytest.mark.asyncio
async def test_api_patch_valid_update_returns_200():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        jid = uuid.uuid4()
        store.set_job(jid, {"status": "processing", "filename": "test.pdf"})

        resp = await ac.patch(
            f"/api/v1/parse/{jid}",
            json={"status": "completed", "candidate_name": "Jane Doe", "processing_time_ms": 820},
            headers=AUTH_HEADERS,
        )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "completed"
        assert data["candidate_name"] == "Jane Doe"
        assert data["processing_time_ms"] == 820
