"""Seed sample job descriptions from data/jobs/job_descriptions.json."""
import asyncio, json
from pathlib import Path

async def main():
    from app.database.session import async_session_factory
    from app.models.job import Job
    data = json.loads(Path('data/jobs/job_descriptions.json').read_text())
    async with async_session_factory() as db:
        for entry in data:
            db.add(Job(**entry))
        await db.commit()
    print(f'Seeded {len(data)} jobs.')

if __name__ == '__main__':
    asyncio.run(main())