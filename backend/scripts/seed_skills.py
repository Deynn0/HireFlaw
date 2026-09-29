"""Seed the skills taxonomy from data/taxonomy/skills.json."""
import asyncio, json
from pathlib import Path

async def main():
    from app.database.session import async_session_factory
    from app.models.skill import Skill
    from sqlalchemy import select
    import uuid

    json_path = Path('data/taxonomy/skills.json')
    if not json_path.exists():
        json_path = Path(__file__).resolve().parents[2] / 'data' / 'taxonomy' / 'skills.json'
    data = json.loads(json_path.read_text(encoding='utf-8'))

    valid_keys = {c.name for c in Skill.__table__.columns}

    async with async_session_factory() as db:
        res = await db.execute(select(Skill.name))
        existing_names = set(res.scalars().all())

        added = 0
        for entry in data:
            if entry.get("name") in existing_names:
                continue
            filtered = {k: v for k, v in entry.items() if k in valid_keys}
            if "id" in filtered and isinstance(filtered["id"], str):
                filtered["id"] = uuid.UUID(filtered["id"])
            skill = Skill(**filtered)
            db.add(skill)
            added += 1
        await db.commit()
    print(f'Seeded {added} new skills from {len(data)} total entries.')

if __name__ == '__main__':
    asyncio.run(main())