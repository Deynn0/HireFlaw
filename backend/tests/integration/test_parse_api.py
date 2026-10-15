"""Integration tests for the parse API endpoint (/api/v1/parse).

Coverage:
  1.  Unauthorized request (missing API key)
  2.  Unauthorized request (invalid API key)
  3.  Missing file field entirely
  4.  Empty file (0 bytes)
  5.  File size exceeds configured limit
  6.  Unsupported file extension (.exe)
  7.  Unsupported file extension (.jpg)
  8.  Corrupt PDF (invalid magic bytes / structure)
  9.  Valid TXT resume upload -> 202 + ParseJobResponse schema
  10. Valid PDF resume upload -> 202 + ParseJobResponse schema
  11. Valid DOCX resume upload -> 202 + ParseJobResponse schema
  12. Get job status for a queued job
  13. Get job status for a non-existent job ID (404)
  14. Get job status with invalid UUID format (422)
  15. Unicode characters in TXT resume content
  16. PDF file with no extractable text (image-only stub)
  17. Missing resume fields in TXT (sparse content)
  18. Parser / pipeline exception -> job marked failed in store
  19. Database session failure -> graceful degradation (store fallback)
  20. Duplicate file uploads -> two distinct job IDs are issued
  21. List parse jobs returns valid list of ParseJobResponse items
  22. List parse jobs requires authentication
  23. Delete parse job -> 204, job no longer in store
  24. Delete nonexistent job -> 204 (idempotent)
  25. Delete parse job requires authentication
  26. Response schema field types are correct
  27. Priority out-of-range values are rejected with 422
  28. Priority boundary values (1 and 10) are accepted
"""

import asyncio
import io
import uuid
import zipfile
from collections.abc import AsyncGenerator
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.exc import OperationalError

from app.config.settings import settings
from app.main import app
from app.schemas.resume import ParseJobResponse
from app.services.candidate_store import store

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

AUTH_HEADERS: dict[str, str] = {"X-API-Key": settings.API_KEY}
PARSE_URL = "/api/v1/parse"


# ---------------------------------------------------------------------------
# Shared async client fixture
# ---------------------------------------------------------------------------


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Async HTTPX test client backed by the FastAPI ASGI app."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


# ---------------------------------------------------------------------------
# File-byte helper factories
# ---------------------------------------------------------------------------


def _minimal_valid_pdf() -> bytes:
    """Return a syntactically minimal PDF that passes all security gates."""
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >>\nendobj\n"
        b"xref\n0 4\n0000000000 65535 f\r\n0000000009 00000 n\r\n"
        b"0000000068 00000 n\r\n0000000125 00000 n\r\n"
        b"trailer\n<< /Size 4 /Root 1 0 R >>\nstartxref\n221\n%%EOF"
    )


def _minimal_valid_docx() -> bytes:
    """Build a bare-minimum DOCX (ZIP) that passes all security gates."""
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(
            "[Content_Types].xml",
            '<?xml version="1.0"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            "</Types>",
        )
        zf.writestr(
            "word/document.xml",
            '<?xml version="1.0"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            "<w:body><w:p><w:r><w:t>John Doe Software Engineer Python</w:t></w:r></w:p></w:body>"
            "</w:document>",
        )
        zf.writestr(
            "_rels/.rels",
            '<?xml version="1.0"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            "</Relationships>",
        )
    return buf.getvalue()


def _image_only_pdf() -> bytes:
    """Return a valid-structure PDF with no text stream (simulates a scanned document)."""
    return (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792]\n"
        b"   /Resources << /XObject << /Im0 4 0 R >> >> >>\nendobj\n"
        b"4 0 obj\n<< /Type /XObject /Subtype /Image /Width 1 /Height 1\n"
        b"   /ColorSpace /DeviceGray /BitsPerComponent 8 /Length 1 >>\n"
        b"stream\n\x00\nendstream\nendobj\n"
        b"xref\n0 5\n0000000000 65535 f\r\n0000000009 00000 n\r\n"
        b"0000000068 00000 n\r\n0000000125 00000 n\r\n0000000240 00000 n\r\n"
        b"trailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n350\n%%EOF"
    )


def _corrupt_pdf() -> bytes:
    """Return bytes that claim to be a PDF but lack the %PDF- magic header."""
    return b"This is definitely not a PDF file\x00\xFF\xFE random garbage bytes"


def _oversized_payload(mb: int) -> bytes:
    """Return a byte payload of the given size in megabytes."""
    return b"A" * (mb * 1024 * 1024)


# ===========================================================================
# 1-2  Authentication
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_missing_api_key_returns_403(client: AsyncClient) -> None:
    """Upload without X-API-Key header must be rejected with 403."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.txt", b"John Doe", "text/plain")},
    )
    assert response.status_code == 403
    assert "Invalid or missing API key." in response.json().get("detail", "")


@pytest.mark.asyncio
async def test_upload_resume_invalid_api_key_returns_403(client: AsyncClient) -> None:
    """Upload with a wrong API key must be rejected with 403."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.txt", b"John Doe", "text/plain")},
        headers={"X-API-Key": "totally-wrong-key-xyz"},
    )
    assert response.status_code == 403
    assert "Invalid or missing API key." in response.json().get("detail", "")


# ===========================================================================
# 3  Missing file field
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_missing_file_field_returns_422(client: AsyncClient) -> None:
    """POST without a 'file' multipart field must return 422 Unprocessable Entity."""
    response = await client.post(
        PARSE_URL,
        headers=AUTH_HEADERS,
        data={"priority": "5"},  # no 'file' key
    )
    assert response.status_code == 422
    assert "detail" in response.json()


# ===========================================================================
# 4  Empty file (0 bytes)
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_empty_file_returns_413(client: AsyncClient) -> None:
    """An empty file (0 bytes) must be rejected by FileSecurityValidator with 413."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.txt", b"", "text/plain")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 413
    data = response.json()
    assert "detail" in data
    detail = data["detail"].lower()
    assert "empty" in detail or "0 bytes" in detail or "size" in detail


# ===========================================================================
# 5  File size limit
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_oversized_file_returns_413(client: AsyncClient) -> None:
    """A file exceeding MAX_FILE_SIZE_MB must be rejected with 413."""
    big_payload = _oversized_payload(mb=settings.MAX_FILE_SIZE_MB + 1)
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.txt", big_payload, "text/plain")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 413
    data = response.json()
    assert "detail" in data
    detail = data["detail"].lower()
    assert "exceed" in detail or "limit" in detail or "size" in detail


# ===========================================================================
# 6-7  Unsupported file extension
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_exe_extension_is_blocked(client: AsyncClient) -> None:
    """An .exe file must be blocked by the file-format validator (400 or 415)."""
    exe_bytes = b"MZ" + b"\x00" * 64  # MZ = Windows PE executable magic
    response = await client.post(
        PARSE_URL,
        files={"file": ("malware.exe", exe_bytes, "application/octet-stream")},
        headers=AUTH_HEADERS,
    )
    # DangerousContentError (400) or FileFormatError (415) are both acceptable
    assert response.status_code in (400, 415)
    assert "detail" in response.json()


@pytest.mark.asyncio
async def test_upload_resume_jpg_extension_is_rejected(client: AsyncClient) -> None:
    """A .jpg file must be rejected with an unsupported format error (400 or 415)."""
    jpeg_stub = b"\xff\xd8\xff\xe0" + b"\x00" * 64  # JPEG magic
    response = await client.post(
        PARSE_URL,
        files={"file": ("photo.jpg", jpeg_stub, "image/jpeg")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code in (400, 415)
    assert "detail" in response.json()


# ===========================================================================
# 8  Corrupt PDF
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_corrupt_pdf_returns_400(client: AsyncClient) -> None:
    """A .pdf file without a valid %PDF- magic header must be rejected with 400."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.pdf", _corrupt_pdf(), "application/pdf")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 400
    data = response.json()
    assert "detail" in data
    detail = data["detail"].lower()
    assert "malformed" in detail or "magic" in detail or "pdf" in detail or "header" in detail


# ===========================================================================
# 9-11  Valid uploads -> 202 + ParseJobResponse schema
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_valid_txt_resume_returns_202_and_valid_schema(
    client: AsyncClient,
) -> None:
    """A well-formed TXT resume must be accepted with 202 and a valid ParseJobResponse."""
    txt_content = (
        "Jane Smith\njane.smith@example.com\n+1-800-555-1234\n"
        "Skills: Python, Django, PostgreSQL, Docker\n"
        "Experience: 5 years at Acme Corp as Senior Engineer\n"
        "Education: B.S. Computer Science, MIT, 2015\n"
    )
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.txt", txt_content.encode(), "text/plain")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    data = response.json()
    job = ParseJobResponse.model_validate(data)
    assert job.job_id is not None
    assert job.status in ("queued", "processing", "completed", "failed")


@pytest.mark.asyncio
async def test_upload_valid_pdf_resume_returns_202_and_valid_schema(
    client: AsyncClient,
) -> None:
    """A structurally valid PDF must be accepted with 202 and a valid ParseJobResponse."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.pdf", _minimal_valid_pdf(), "application/pdf")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    data = response.json()
    job = ParseJobResponse.model_validate(data)
    assert job.job_id is not None
    assert job.status in ("queued", "processing", "completed", "failed")


@pytest.mark.asyncio
async def test_upload_valid_docx_resume_returns_202_and_valid_schema(
    client: AsyncClient,
) -> None:
    """A valid DOCX file must be accepted with 202 and a valid ParseJobResponse."""
    docx_mime = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )
    response = await client.post(
        PARSE_URL,
        files={"file": ("resume.docx", _minimal_valid_docx(), docx_mime)},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    data = response.json()
    job = ParseJobResponse.model_validate(data)
    assert job.job_id is not None
    assert job.status in ("queued", "processing", "completed", "failed")


# ===========================================================================
# 12-14  Job status polling
# ===========================================================================


@pytest.mark.asyncio
async def test_get_job_status_for_queued_job_returns_200(client: AsyncClient) -> None:
    """Polling a job ID returned from upload must yield the matching job record."""
    upload_resp = await client.post(
        PARSE_URL,
        files={
            "file": (
                "resume.txt",
                b"Alice Walker\nalice@example.com\nSkills: Java",
                "text/plain",
            )
        },
        headers=AUTH_HEADERS,
    )
    assert upload_resp.status_code == 202
    job_id = upload_resp.json()["job_id"]

    status_resp = await client.get(f"{PARSE_URL}/{job_id}", headers=AUTH_HEADERS)
    assert status_resp.status_code == 200

    job = ParseJobResponse.model_validate(status_resp.json())
    assert str(job.job_id) == job_id
    assert job.status in ("queued", "processing", "completed", "failed")


@pytest.mark.asyncio
async def test_get_job_status_nonexistent_job_returns_404(client: AsyncClient) -> None:
    """Polling a job ID that was never created must return 404."""
    nonexistent_id = str(uuid.uuid4())
    response = await client.get(f"{PARSE_URL}/{nonexistent_id}", headers=AUTH_HEADERS)
    assert response.status_code == 404
    assert "Job not found." in response.json().get("detail", "")


@pytest.mark.asyncio
async def test_get_job_status_invalid_uuid_returns_422(client: AsyncClient) -> None:
    """Polling with a non-UUID path segment must return 422."""
    response = await client.get(f"{PARSE_URL}/not-a-real-uuid", headers=AUTH_HEADERS)
    assert response.status_code == 422


# ===========================================================================
# 15  Unicode characters
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_resume_with_unicode_content_returns_202(client: AsyncClient) -> None:
    """TXT resume with CJK, Arabic, and accented Latin characters must be accepted."""
    unicode_resume = (
        "\u540d\u524d: \u5c71\u7530 \u592a\u90ce\n"
        "\u30e1\u30fc\u30eb: taro.yamada@example.jp\n"
        "\u30b9\u30ad\u30eb: Python, \u6a5f\u68b0\u5b66\u7fd2, Docker\n"
        "R\u00e9sum\u00e9 for S\u00f8ren \u00d8rsted\n"
        "\u0627\u0644\u0628\u0631\u064a\u062f: soren@example.dk\n"
        "Comp\u00e9tences: C++, Rust, PyTorch\n"
    )
    response = await client.post(
        PARSE_URL,
        files={
            "file": (
                "resume_unicode.txt",
                unicode_resume.encode("utf-8"),
                "text/plain",
            )
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    job = ParseJobResponse.model_validate(response.json())
    assert job.job_id is not None


# ===========================================================================
# 16  PDF with no extractable text (image-only / scanned PDF)
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_image_only_pdf_is_accepted_and_queued(client: AsyncClient) -> None:
    """An image-only PDF must pass security gates and be enqueued (async parsing handles it)."""
    response = await client.post(
        PARSE_URL,
        files={"file": ("scanned_resume.pdf", _image_only_pdf(), "application/pdf")},
        headers=AUTH_HEADERS,
    )
    # Text extraction failures are surfaced asynchronously, not at upload time.
    assert response.status_code == 202
    job = ParseJobResponse.model_validate(response.json())
    assert job.status in ("queued", "processing", "completed", "failed")


# ===========================================================================
# 17  TXT resume with missing resume fields (sparse content)
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_txt_resume_with_no_resume_fields_is_accepted(
    client: AsyncClient,
) -> None:
    """A TXT file with no name/email/skills/experience must still be enqueued (validation async)."""
    sparse_content = b"This document contains no useful resume information whatsoever."
    response = await client.post(
        PARSE_URL,
        files={"file": ("sparse.txt", sparse_content, "text/plain")},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    job = ParseJobResponse.model_validate(response.json())
    assert job.job_id is not None


# ===========================================================================
# 18  Parser / pipeline exception -> job marked failed in store
# ===========================================================================


@pytest.mark.asyncio
async def test_pipeline_exception_marks_job_as_failed_in_store(
    client: AsyncClient,
) -> None:
    """When the LangGraph pipeline raises an exception, the store must record status=failed."""

    async def _crash(state: dict[str, Any]) -> dict[str, Any]:
        raise RuntimeError("Simulated parser crash: GPU OOM error")

    with patch("app.orchestration.graph.pipeline.ainvoke", side_effect=_crash):
        response = await client.post(
            PARSE_URL,
            files={
                "file": ("resume.txt", b"Test content for pipeline crash", "text/plain")
            },
            headers=AUTH_HEADERS,
        )
        assert response.status_code == 202
        job_id = response.json()["job_id"]

    # Give the background task time to propagate the exception into the store.
    await asyncio.sleep(0.3)

    job_data = store.get_job(job_id)
    # If the background task wrote the failure before we checked:
    if job_data is not None:
        assert job_data.get("status") == "failed", (
            f"Expected status='failed', got {job_data.get('status')!r}"
        )
        assert job_data.get("error") is not None


# ===========================================================================
# 19  Database session failure -> graceful degradation (store fallback)
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_with_db_session_failure_falls_back_and_does_not_leak_credentials(
    client: AsyncClient,
) -> None:
    """If the DB session factory raises, the endpoint must still return 202 (store fallback)."""
    db_error = OperationalError(
        statement="BEGIN",
        params={},
        orig=Exception(
            "FATAL: could not connect to postgresql://user:secret_pw@db.internal:5432/resume"
        ),
    )

    # Patch the session factory so every __aenter__ raises db_error
    broken_ctx = MagicMock()
    broken_ctx.__aenter__ = AsyncMock(side_effect=db_error)
    broken_ctx.__aexit__ = AsyncMock(return_value=False)

    with patch(
        "app.database.session.async_session_factory",
        return_value=broken_ctx,
    ):
        response = await client.post(
            PARSE_URL,
            files={
                "file": ("resume.txt", b"DB failure test resume content", "text/plain")
            },
            headers=AUTH_HEADERS,
        )

    assert response.status_code == 202
    job = ParseJobResponse.model_validate(response.json())
    assert job.job_id is not None

    # Sensitive DB connection strings must never appear in the HTTP response.
    assert "secret_pw" not in response.text
    assert "db.internal" not in response.text
    assert "postgresql://" not in response.text


# ===========================================================================
# 20  Duplicate uploads -> two distinct job IDs
# ===========================================================================


@pytest.mark.asyncio
async def test_duplicate_uploads_produce_distinct_job_ids(client: AsyncClient) -> None:
    """Uploading the same file bytes twice must produce two independent job records."""
    identical_content = b"Bob Builder\nbob@example.com\nSkills: Masonry, CAD"
    filename = "bob_resume.txt"

    resp1 = await client.post(
        PARSE_URL,
        files={"file": (filename, identical_content, "text/plain")},
        headers=AUTH_HEADERS,
    )
    resp2 = await client.post(
        PARSE_URL,
        files={"file": (filename, identical_content, "text/plain")},
        headers=AUTH_HEADERS,
    )

    assert resp1.status_code == 202
    assert resp2.status_code == 202

    job_id_1 = resp1.json()["job_id"]
    job_id_2 = resp2.json()["job_id"]
    assert job_id_1 != job_id_2, "Duplicate uploads must not reuse the same job_id"


# ===========================================================================
# 21-22  List parse jobs
# ===========================================================================


@pytest.mark.asyncio
async def test_list_parse_jobs_returns_200_with_valid_schema(client: AsyncClient) -> None:
    """GET /parse must return 200 with a list of ParseJobResponse objects."""
    # Ensure at least one job exists before listing
    await client.post(
        PARSE_URL,
        files={"file": ("list_test.txt", b"List test resume content", "text/plain")},
        headers=AUTH_HEADERS,
    )

    response = await client.get(PARSE_URL, headers=AUTH_HEADERS)
    assert response.status_code == 200

    jobs = response.json()
    assert isinstance(jobs, list)
    assert len(jobs) >= 1

    for item in jobs:
        validated = ParseJobResponse.model_validate(item)
        assert validated.job_id is not None
        assert validated.status in (
            "queued",
            "processing",
            "completed",
            "failed",
            "pending",
        )


@pytest.mark.asyncio
async def test_list_parse_jobs_requires_authentication(client: AsyncClient) -> None:
    """GET /parse without an API key must return 403."""
    response = await client.get(PARSE_URL)
    assert response.status_code == 403


# ===========================================================================
# 23-25  Delete parse job
# ===========================================================================


@pytest.mark.asyncio
async def test_delete_parse_job_returns_204_and_removes_job_from_store(
    client: AsyncClient,
) -> None:
    """DELETE /parse/{job_id} must return 204 and erase the job from the store."""
    upload_resp = await client.post(
        PARSE_URL,
        files={"file": ("delete_me.txt", b"Resume to be deleted", "text/plain")},
        headers=AUTH_HEADERS,
    )
    assert upload_resp.status_code == 202
    job_id = upload_resp.json()["job_id"]

    del_resp = await client.delete(f"{PARSE_URL}/{job_id}", headers=AUTH_HEADERS)
    assert del_resp.status_code == 204

    # The store must no longer contain this job
    assert store.get_job(job_id) is None

    # Subsequent GET must return 404
    poll_resp = await client.get(f"{PARSE_URL}/{job_id}", headers=AUTH_HEADERS)
    assert poll_resp.status_code == 404


@pytest.mark.asyncio
async def test_delete_nonexistent_job_returns_204_idempotent(client: AsyncClient) -> None:
    """DELETE for an unknown job ID must return 204 (idempotent operation)."""
    nonexistent_id = str(uuid.uuid4())
    response = await client.delete(f"{PARSE_URL}/{nonexistent_id}", headers=AUTH_HEADERS)
    assert response.status_code == 204


@pytest.mark.asyncio
async def test_delete_parse_job_requires_authentication(client: AsyncClient) -> None:
    """DELETE without an API key must return 403."""
    some_id = str(uuid.uuid4())
    response = await client.delete(f"{PARSE_URL}/{some_id}")
    assert response.status_code == 403


# ===========================================================================
# 26  Response schema field type verification
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_response_has_correct_field_types(client: AsyncClient) -> None:
    """The 202 response body must contain correctly typed ParseJobResponse fields."""
    response = await client.post(
        PARSE_URL,
        files={
            "file": ("schema_check.txt", b"Schema type check resume content", "text/plain")
        },
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 202
    data = response.json()

    assert isinstance(data["job_id"], str)
    assert isinstance(data["status"], str)

    if data.get("estimated_seconds") is not None:
        assert isinstance(data["estimated_seconds"], int)

    if data.get("processing_time_ms") is not None:
        assert isinstance(data["processing_time_ms"], int)

    if data.get("filename") is not None:
        assert isinstance(data["filename"], str)

    if data.get("candidate_id") is not None:
        # Must parse as a valid UUID
        uuid.UUID(data["candidate_id"])


# ===========================================================================
# 27-28  Priority field boundary validation
# ===========================================================================


@pytest.mark.asyncio
async def test_upload_priority_out_of_range_returns_422(client: AsyncClient) -> None:
    """Priority values outside the [1, 10] range must be rejected with 422."""
    for bad_priority in ("0", "11", "-1", "100"):
        response = await client.post(
            PARSE_URL,
            files={"file": ("resume.txt", b"Priority test content", "text/plain")},
            data={"priority": bad_priority},
            headers=AUTH_HEADERS,
        )
        assert response.status_code == 422, (
            f"Expected 422 for priority={bad_priority!r}, got {response.status_code}"
        )


@pytest.mark.asyncio
async def test_upload_priority_boundary_values_1_and_10_are_accepted(
    client: AsyncClient,
) -> None:
    """Priority values at the boundaries (1 and 10) must be accepted with 202."""
    for priority in ("1", "10"):
        response = await client.post(
            PARSE_URL,
            files={"file": ("resume.txt", b"Priority boundary resume content", "text/plain")},
            data={"priority": priority},
            headers=AUTH_HEADERS,
        )
        assert response.status_code == 202, (
            f"Expected 202 for priority={priority!r}, got {response.status_code}"
        )
