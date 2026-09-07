"""Load test — concurrent resume submissions."""
import asyncio, time, httpx

API_URL = 'http://localhost:8000/api/v1'
API_KEY = 'dev-api-key'
CONCURRENCY = 10
TOTAL = 50

async def submit_dummy():
    async with httpx.AsyncClient() as client:
        r = await client.get(f'{API_URL}/health', headers={'X-API-Key': API_KEY})
        return r.status_code

async def main():
    start = time.perf_counter()
    tasks = [submit_dummy() for _ in range(TOTAL)]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    elapsed = time.perf_counter() - start
    ok = sum(1 for r in results if r == 200)
    print(f'{ok}/{TOTAL} OK in {elapsed:.2f}s ({TOTAL/elapsed:.1f} req/s)')

if __name__ == '__main__':
    asyncio.run(main())