"""Seed the skills taxonomy from data/taxonomy/skills.json."""
import asyncio, json
from pathlib import Path

async def main():
    from app.database.session import async_session_factory
    from app.models.skill import Skill
    data = json.loads(Path('data/taxonomy/skills.json').read_text())
    async with async_session_factory() as db:
        for entry in data:
            skill = Skill(**entry)
            db.add(skill)
        await db.commit()
    print(f'Seeded {len(data)} skills.')

if __name__ == '__main__':
    asyncio.run(main())