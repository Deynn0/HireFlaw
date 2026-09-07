"""Latency benchmark — p50/p95/p99 parse times."""
import asyncio, time, statistics, httpx

API_URL = 'http://localhost:8000/api/v1'
N = 100

async def ping():
    async with httpx.AsyncClient() as client:
        t0 = time.perf_counter()
        await client.get(f'{API_URL}/health')
        return (time.perf_counter() - t0) * 1000

async def main():
    latencies = await asyncio.gather(*[ping() for _ in range(N)])
    s = sorted(latencies)
    print(f'p50={s[int(N*0.50)]:.1f}ms  p95={s[int(N*0.95)]:.1f}ms  p99={s[int(N*0.99)]:.1f}ms')

if __name__ == '__main__':
    asyncio.run(main())