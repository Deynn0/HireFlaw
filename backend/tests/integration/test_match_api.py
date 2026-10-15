"""Integration tests for the matching API."""

import uuid
from collections.abc import AsyncGenerator
from unittest.mock import patch

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import select
from sqlalchemy.exc import OperationalError

from app.config.settings import settings
from app.database.database import init_db
from app.database.session import async_session_factory
from app.main import app
from app.models.candidate import Candidate
from app.models.job import Job
from app.models.match import Match
from app.schemas.matching import MatchResponse
from app.services.candidate_store import DEFAULT_CANDIDATES, DEFAULT_JOB_POSTINGS, store

AUTH_HEADERS = {"X-API-Key": settings.API_KEY}


@pytest.fixture(autouse=True)
def ensure_sample_data() -> None:
    """Ensure at least sample candidates and jobs exist in store."""
    cands = store.list_candidates(page=1, page_size=10)["items"]
    if not cands:
        for c in DEFAULT_CANDIDATES:
            store.add_candidate(c)
    jobs = store.list_job_postings()
    if not jobs:
        for j in DEFAULT_JOB_POSTINGS:
            store.create_job_posting(j)


@pytest.fixture
def valid_candidate_id() -> str:
    cands = store.list_candidates(page=1, page_size=10)["items"]
    return str(cands[0]["id"])


@pytest.fixture
def valid_job_id() -> str:
    jobs = store.list_job_postings()
    return str(jobs[0]["id"])


@pytest.fixture
async def client() -> AsyncGenerator[AsyncClient, None]:
    """Async HTTP test client."""
    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test",
    ) as ac:
        yield ac


@pytest.mark.asyncio
async def test_match_api_success(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """1. Valid request returns a successful response (200 or expected status)."""
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": valid_job_id,
        "weights": {
            "skills": 0.50,
            "experience": 0.25,
            "education": 0.10,
            "semantic": 0.15,
        },
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["candidate_id"] == valid_candidate_id
    assert data["job_id"] == valid_job_id
    assert "overall_score" in data


@pytest.mark.asyncio
async def test_match_api_empty_request(client: AsyncClient) -> None:
    """2. Empty request body is handled correctly."""
    response = await client.post(
        "/api/v1/matching/match",
        json={},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422
    data = response.json()
    assert "detail" in data


@pytest.mark.asyncio
async def test_match_api_missing_required_fields(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """3. Missing required fields return a validation error."""
    # Missing job_id
    response = await client.post(
        "/api/v1/matching/match",
        json={"candidate_id": valid_candidate_id},
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422
    errors = response.json().get("detail", [])
    assert any("job_id" in str(err.get("loc", [])) for err in errors)

    # Missing candidate_id
    response2 = await client.post(
        "/api/v1/matching/match",
        json={"job_id": valid_job_id},
        headers=AUTH_HEADERS,
    )
    assert response2.status_code == 422
    errors2 = response2.json().get("detail", [])
    assert any("candidate_id" in str(err.get("loc", [])) for err in errors2)


@pytest.mark.asyncio
async def test_match_api_invalid_input_types(client: AsyncClient) -> None:
    """4. Incorrect data types are rejected."""
    payload = {
        "candidate_id": 12345,
        "job_id": True,
        "weights": "not-a-valid-weights-dict",
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_match_api_invalid_id_format(client: AsyncClient) -> None:
    """5. Invalid candidate/job ID format is handled correctly."""
    payload = {
        "candidate_id": "not-a-uuid",
        "job_id": "invalid-job-id-1234",
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_match_api_nonexistent_candidate(
    client: AsyncClient,
    valid_job_id: str,
) -> None:
    """6. Request with a candidate ID that does not exist is handled correctly."""
    nonexistent_cid = str(uuid.uuid4())
    payload = {
        "candidate_id": nonexistent_cid,
        "job_id": valid_job_id,
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 404
    data = response.json()
    assert "Candidate not found." in data.get("detail", "")


@pytest.mark.asyncio
async def test_match_api_nonexistent_job(
    client: AsyncClient,
    valid_candidate_id: str,
) -> None:
    """7. Request with a job ID that does not exist is handled correctly."""
    nonexistent_jid = str(uuid.uuid4())
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": nonexistent_jid,
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 404
    data = response.json()
    assert "Job not found." in data.get("detail", "")


@pytest.mark.asyncio
async def test_match_api_no_matching_results(
    client: AsyncClient,
    valid_job_id: str,
) -> None:
    """8. Valid input with no matching results returns the expected empty response."""
    nonexistent_candidates = [str(uuid.uuid4()), str(uuid.uuid4())]
    payload = {
        "job_id": valid_job_id,
        "candidate_ids": nonexistent_candidates,
    }
    response = await client.post(
        "/api/v1/matching/rank",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    assert data["job_id"] == valid_job_id
    assert data["rankings"] == []


@pytest.mark.asyncio
async def test_match_api_multiple_matches(
    client: AsyncClient,
    valid_job_id: str,
) -> None:
    """9. Multiple matching results are returned correctly."""
    cands = store.list_candidates(page=1, page_size=10)["items"]
    target_cids = [str(cands[0]["id"]), str(cands[1]["id"])]
    payload = {
        "job_id": valid_job_id,
        "candidate_ids": target_cids,
    }
    response = await client.post(
        "/api/v1/matching/rank",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()
    rankings = data.get("rankings", [])
    assert len(rankings) == 2
    returned_cids = {r["candidate_id"] for r in rankings}
    assert returned_cids == set(target_cids)


@pytest.mark.asyncio
async def test_match_api_match_score_range(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """10. Match scores stay within the expected range, such as 0–100 (or 0.0–1.0)."""
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": valid_job_id,
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()

    for score_key in [
        "overall_score",
        "skill_score",
        "experience_score",
        "education_score",
        "semantic_score",
    ]:
        score = data[score_key]
        assert 0.0 <= score <= 1.0, f"{score_key} ({score}) out of range [0.0, 1.0]"


@pytest.mark.asyncio
async def test_match_api_result_ordering(
    client: AsyncClient,
    valid_job_id: str,
) -> None:
    """11. Results are sorted by score if ranking is part of the API contract."""
    cands = store.list_candidates(page=1, page_size=10)["items"]
    cids = [str(c["id"]) for c in cands[:5]]
    payload = {
        "job_id": valid_job_id,
        "candidate_ids": cids,
        "top_k": 10,
    }
    response = await client.post(
        "/api/v1/matching/rank",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    rankings = response.json().get("rankings", [])
    assert len(rankings) >= 2

    # Scores must be in descending order
    scores = [r["overall_score"] for r in rankings]
    assert scores == sorted(scores, reverse=True)

    # Ranks must be sequentially assigned starting from 1
    ranks = [r["rank"] for r in rankings]
    assert ranks == list(range(1, len(rankings) + 1))


@pytest.mark.asyncio
async def test_match_api_database_error(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """12. Database failures are handled without exposing internal error details."""
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": valid_job_id,
    }
    # Simulate an internal DB exception containing sensitive credentials
    fake_db_error = OperationalError(
        statement="SELECT * FROM candidates",
        params={},
        orig=Exception("FATAL: connection to postgresql://user:secret_pw@db.internal:5432 failed"),
    )

    with patch("app.services.matching_service.MatchingService.match", side_effect=fake_db_error):
        response = await client.post(
            "/api/v1/matching/match",
            json=payload,
            headers=AUTH_HEADERS,
        )

    assert response.status_code == 500
    data = response.json()
    assert "secret_pw" not in response.text
    assert "db.internal" not in response.text
    assert data.get("detail") == "An internal processing error occurred while handling your request."


@pytest.mark.asyncio
async def test_match_api_unauthorized(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """13. Missing or invalid authentication is rejected, if the endpoint requires authentication."""
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": valid_job_id,
    }
    # Missing API Key header
    resp_missing = await client.post("/api/v1/matching/match", json=payload)
    assert resp_missing.status_code == 403
    assert "Invalid or missing API key." in resp_missing.json().get("detail", "")

    # Invalid API Key header
    resp_invalid = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers={"X-API-Key": "invalid-secret-key"},
    )
    assert resp_invalid.status_code == 403
    assert "Invalid or missing API key." in resp_invalid.json().get("detail", "")


@pytest.mark.asyncio
async def test_match_api_response_schema(
    client: AsyncClient,
    valid_candidate_id: str,
    valid_job_id: str,
) -> None:
    """14. Response fields and data types match the expected schema."""
    payload = {
        "candidate_id": valid_candidate_id,
        "job_id": valid_job_id,
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()

    # Validate against MatchResponse schema
    validated = MatchResponse.model_validate(data)
    assert str(validated.candidate_id) == valid_candidate_id
    assert str(validated.job_id) == valid_job_id
    assert isinstance(validated.overall_score, float)
    assert isinstance(validated.skill_score, float)
    assert isinstance(validated.experience_score, float)
    assert isinstance(validated.education_score, float)
    assert isinstance(validated.semantic_score, float)
    assert isinstance(validated.gap_analysis, dict)
    assert "missing_skills" in validated.gap_analysis
    assert "matched_skills" in validated.gap_analysis
    assert "additional_skills" in validated.gap_analysis


@pytest.mark.asyncio
async def test_match_api_database_integration(client: AsyncClient) -> None:
    """15. Matching results correctly reflect the data stored in the test database."""
    await init_db()

    cand_id = uuid.uuid4()
    job_id = uuid.uuid4()

    # Insert candidate and job into the test database
    async with async_session_factory() as session:
        test_candidate = Candidate(
            id=cand_id,
            name="Integration Test Candidate",
            email=f"candidate-{cand_id}@example.com",
            years_experience=7.5,
        )
        test_job = Job(
            id=job_id,
            title="Integration Test Job",
            company="Test Corp",
            required_skills=[{"name": "Python"}, {"name": "Docker"}],
            min_experience_years=3.0,
        )
        session.add_all([test_candidate, test_job])
        await session.commit()

    # Request matching via API
    payload = {
        "candidate_id": str(cand_id),
        "job_id": str(job_id),
    }
    response = await client.post(
        "/api/v1/matching/match",
        json=payload,
        headers=AUTH_HEADERS,
    )
    assert response.status_code == 200
    data = response.json()

    # Validate matching results reflect DB candidate and job data
    assert data["candidate_id"] == str(cand_id)
    assert data["job_id"] == str(job_id)
    assert data["gap_analysis"]["candidate_exp"] == 7.5
    assert data["gap_analysis"]["required_exp"] == 3.0
    assert data["experience_score"] == 1.0  # 7.5 > 3.0 -> 1.0 maxed

    # Verify that the match record is persisted in the database matches table
    async with async_session_factory() as session:
        match_stmt = select(Match).where(
            Match.candidate_id == cand_id,
            Match.job_id == job_id,
        )
        res = await session.execute(match_stmt)
        persisted_match = res.scalar_one_or_none()
        assert persisted_match is not None
        assert persisted_match.overall_score is not None
        assert float(persisted_match.overall_score) == pytest.approx(data["overall_score"], abs=1e-2)