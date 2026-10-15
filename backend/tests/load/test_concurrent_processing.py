"""Load test — concurrent resume submissions.

Runs TOTAL upload requests against a live server, capping in-flight requests
to CONCURRENCY at any moment via an asyncio.Semaphore.  After each upload it
polls the job-status endpoint once to confirm the job was recorded.

Usage (standalone, server must be running):
    python -m tests.load.test_concurrent_processing

Usage (pytest — skipped automatically when the server is unreachable):
    pytest tests/load/test_concurrent_processing.py -v -s
"""

from __future__ import annotations

import asyncio
import statistics
import time
from dataclasses import dataclass, field

import httpx
import pytest

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

API_URL: str = "http://localhost:8000/api/v1"
API_KEY: str = "dev-api-key"

#: Maximum number of requests in-flight at one time.
CONCURRENCY: int = 10

#: Total number of upload requests to fire.
TOTAL: int = 50

#: Per-request timeout in seconds.
REQUEST_TIMEOUT: float = 30.0

#: Minimum acceptable success-rate percentage before the test is marked failed.
MIN_SUCCESS_RATE_PCT: float = 95.0

# ---------------------------------------------------------------------------
# Minimal valid TXT resume payload used for every request.
# ---------------------------------------------------------------------------

_SAMPLE_RESUME: bytes = (
    b"John Load-Test\n"
    b"loadtest@example.com\n"
    b"+1-800-555-0000\n"
    b"Skills: Python, FastAPI, PostgreSQL, Docker\n"
    b"Experience: 3 years at Acme Corp as Backend Engineer\n"
    b"Education: B.S. Computer Science, MIT, 2020\n"
)


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class RequestResult:
    """Captures the outcome of a single upload + status-poll round trip."""

    index: int
    upload_status: int = 0
    poll_status: int | None = None
    job_id: str | None = None
    latency_ms: float = 0.0
    error: str | None = None

    @property
    def succeeded(self) -> bool:
        """True when the upload was accepted (202) and the job was found (200)."""
        return self.upload_status == 202 and self.poll_status == 200


# ---------------------------------------------------------------------------
# Worker
# ---------------------------------------------------------------------------


async def _submit_and_poll(
    index: int,
    client: httpx.AsyncClient,
    semaphore: asyncio.Semaphore,
) -> RequestResult:
    """Upload one resume then poll its status, respecting the concurrency cap."""
    result = RequestResult(index=index)
    t0 = time.perf_counter()

    async with semaphore:
        try:
            # ── 1. Upload ──────────────────────────────────────────────────
            upload_resp = await client.post(
                f"{API_URL}/parse",
                files={"file": (f"resume_{index}.txt", _SAMPLE_RESUME, "text/plain")},
                data={"priority": "5"},
            )
            result.upload_status = upload_resp.status_code

            if upload_resp.status_code == 202:
                body = upload_resp.json()
                result.job_id = body.get("job_id")

                # ── 2. Poll status ─────────────────────────────────────────
                if result.job_id:
                    poll_resp = await client.get(f"{API_URL}/parse/{result.job_id}")
                    result.poll_status = poll_resp.status_code
            else:
                result.error = upload_resp.text[:200]

        except httpx.TimeoutException as exc:
            result.error = f"Timeout: {exc}"
        except httpx.RequestError as exc:
            result.error = f"RequestError: {exc}"
        except Exception as exc:  # noqa: BLE001
            result.error = f"Unexpected: {exc}"

    result.latency_ms = (time.perf_counter() - t0) * 1_000
    return result


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------


async def run_load_test(
    total: int = TOTAL,
    concurrency: int = CONCURRENCY,
) -> list[RequestResult]:
    """Fire *total* requests with at most *concurrency* in-flight at a time."""
    semaphore = asyncio.Semaphore(concurrency)
    headers = {"X-API-Key": API_KEY}

    async with httpx.AsyncClient(
        headers=headers,
        timeout=REQUEST_TIMEOUT,
        limits=httpx.Limits(
            max_connections=concurrency + 5,
            max_keepalive_connections=concurrency,
        ),
    ) as client:
        tasks = [
            _submit_and_poll(i, client, semaphore) for i in range(total)
        ]
        results: list[RequestResult] = await asyncio.gather(*tasks)

    return results


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------


@dataclass
class LoadTestReport:
    """Aggregated statistics computed from a list of RequestResult objects."""

    results: list[RequestResult]

    total: int = field(init=False)
    succeeded: int = field(init=False)
    failed: int = field(init=False)
    errors: int = field(init=False)
    success_rate_pct: float = field(init=False)
    throughput_rps: float = field(init=False)
    elapsed_s: float = field(init=False)

    p50_ms: float = field(init=False)
    p95_ms: float = field(init=False)
    p99_ms: float = field(init=False)
    min_ms: float = field(init=False)
    max_ms: float = field(init=False)

    status_counts: dict[int, int] = field(init=False)
    error_messages: list[str] = field(init=False)

    def __post_init__(self) -> None:
        self.total = len(self.results)
        self.succeeded = sum(1 for r in self.results if r.succeeded)
        self.failed = sum(
            1 for r in self.results if not r.succeeded and not r.error
        )
        self.errors = sum(1 for r in self.results if r.error)
        self.success_rate_pct = (
            (self.succeeded / self.total * 100) if self.total else 0.0
        )

        latencies = [r.latency_ms for r in self.results]
        # Wall-clock elapsed ≈ max latency when all tasks overlap at concurrency cap
        wall_ms = max(latencies) if latencies else 0.0
        self.elapsed_s = wall_ms / 1_000
        self.throughput_rps = (
            self.total / self.elapsed_s if self.elapsed_s > 0 else 0.0
        )

        sorted_lat = sorted(latencies)
        self.min_ms = sorted_lat[0] if sorted_lat else 0.0
        self.max_ms = sorted_lat[-1] if sorted_lat else 0.0
        self.p50_ms = statistics.median(sorted_lat) if sorted_lat else 0.0
        self.p95_ms = _percentile(sorted_lat, 95)
        self.p99_ms = _percentile(sorted_lat, 99)

        self.status_counts = {}
        for r in self.results:
            code = r.upload_status or 0
            self.status_counts[code] = self.status_counts.get(code, 0) + 1

        self.error_messages = [r.error for r in self.results if r.error is not None]

    def print(self) -> None:
        """Print a human-readable summary to stdout."""
        sep = "─" * 56
        print(f"\n{sep}")
        print("  Concurrent Resume Processing — Load Test Report")
        print(sep)
        print(f"  Total requests   : {self.total}")
        print(f"  Concurrency      : {CONCURRENCY}")
        print(f"  Succeeded        : {self.succeeded}  ({self.success_rate_pct:.1f}%)")
        print(f"  Failed (non-2xx) : {self.failed}")
        print(f"  Errors (network) : {self.errors}")
        print(f"  Elapsed          : {self.elapsed_s:.2f}s")
        print(f"  Throughput       : {self.throughput_rps:.1f} req/s")
        print("\n  Latency (upload + poll round-trip)")
        print(f"    min  : {self.min_ms:>8.1f} ms")
        print(f"    p50  : {self.p50_ms:>8.1f} ms")
        print(f"    p95  : {self.p95_ms:>8.1f} ms")
        print(f"    p99  : {self.p99_ms:>8.1f} ms")
        print(f"    max  : {self.max_ms:>8.1f} ms")
        print("\n  Upload HTTP status breakdown")
        for code, count in sorted(self.status_counts.items()):
            print(f"    {code}  : {count}")
        if self.error_messages:
            print(f"\n  First {min(5, len(self.error_messages))} error(s):")
            for msg in self.error_messages[:5]:
                print(f"    • {msg}")
        print(sep)


def _percentile(sorted_data: list[float], pct: int) -> float:
    """Return the *pct*-th percentile of a pre-sorted list."""
    if not sorted_data:
        return 0.0
    k = (len(sorted_data) - 1) * pct / 100
    lo = int(k)
    hi = lo + 1
    if hi >= len(sorted_data):
        return sorted_data[-1]
    return sorted_data[lo] + (k - lo) * (sorted_data[hi] - sorted_data[lo])


# ---------------------------------------------------------------------------
# Pytest integration
# ---------------------------------------------------------------------------


def _server_is_reachable() -> bool:
    """Return True if the local server answers the health endpoint."""
    try:
        r = httpx.get(f"{API_URL}/health", timeout=3.0)
        return r.status_code == 200
    except Exception:
        return False


@pytest.mark.skipif(
    not _server_is_reachable(),
    reason=f"Live server not reachable at {API_URL}",
)
def test_concurrent_resume_uploads_meet_success_rate_threshold() -> None:
    """All concurrent uploads must succeed at >= MIN_SUCCESS_RATE_PCT."""
    results = asyncio.run(run_load_test())
    report = LoadTestReport(results)
    report.print()

    assert report.success_rate_pct >= MIN_SUCCESS_RATE_PCT, (
        f"Success rate {report.success_rate_pct:.1f}% is below "
        f"the {MIN_SUCCESS_RATE_PCT}% threshold "
        f"({report.succeeded}/{report.total} succeeded)."
    )


@pytest.mark.skipif(
    not _server_is_reachable(),
    reason=f"Live server not reachable at {API_URL}",
)
def test_p95_latency_under_10_seconds() -> None:
    """p95 round-trip latency (upload + status-poll) must stay below 10 000 ms."""
    results = asyncio.run(run_load_test(total=20, concurrency=5))
    report = LoadTestReport(results)
    report.print()

    assert report.p95_ms < 10_000, (
        f"p95 latency {report.p95_ms:.0f} ms exceeds the 10 000 ms budget."
    )


# ---------------------------------------------------------------------------
# Standalone entry point
# ---------------------------------------------------------------------------


async def _main() -> None:
    print(
        f"\nStarting load test: {TOTAL} requests, "
        f"concurrency={CONCURRENCY}, timeout={REQUEST_TIMEOUT}s"
    )
    results = await run_load_test()
    report = LoadTestReport(results)
    report.print()

    if report.success_rate_pct < MIN_SUCCESS_RATE_PCT:
        raise SystemExit(
            f"\nFAILED — success rate {report.success_rate_pct:.1f}% "
            f"< {MIN_SUCCESS_RATE_PCT}% threshold"
        )


if __name__ == "__main__":
    asyncio.run(_main())
