"""Concurrent load test using asyncio."""
import asyncio, time, httpx

API_URL = 'http://localhost:8000/api/v1'
USERS = 50
DURATION = 60  # seconds

async def user_loop(session: httpx.AsyncClient, end_time: float):
    count = 0
    while time.time() < end_time:
        await session.get(f'{API_URL}/health')
        count += 1
    return count

async def main():
    end_time = time.time() + DURATION
    async with httpx.AsyncClient() as session:
        tasks = [user_loop(session, end_time) for _ in range(USERS)]
        results = await asyncio.gather(*tasks)
    total = sum(results)
    print(f'Total requests: {total} over {DURATION}s = {total/DURATION:.1f} req/s')

if __name__ == '__main__':
    asyncio.run(main())