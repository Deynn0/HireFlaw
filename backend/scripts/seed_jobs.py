"""Seed sample job descriptions from data/jobs/job_descriptions.json."""
import asyncio
import json
import sys
from pathlib import Path

# Ensure backend directory is in sys.path when executed directly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


async def main() -> None:
    from app.database.session import async_session_factory
    from app.models.job import Job

    json_path = Path("data/jobs/job_descriptions.json")
    if not json_path.exists():
        json_path = Path(__file__).resolve().parents[2] / "data" / "jobs" / "job_descriptions.json"

    data = json.loads(json_path.read_text(encoding="utf-8"))
    async with async_session_factory() as db:
        for entry in data:
            db.add(Job(**entry))
        await db.commit()
    print(f"Seeded {len(data)} jobs.")


if __name__ == "__main__":
    asyncio.run(main())