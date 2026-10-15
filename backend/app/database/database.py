"""Database engine initialisation."""

import json
import sqlite3
from pathlib import Path
from typing import Any

from sqlalchemy import ARRAY
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine
from sqlalchemy.ext.compiler import compiles

from app.config.settings import settings
from app.database.base import Base

# Register SQLite DDL compilation fallbacks for PostgreSQL-specific types
sqlite3.register_adapter(list, json.dumps)
sqlite3.register_adapter(dict, json.dumps)


@compiles(JSONB, "sqlite")
def compile_jsonb_sqlite(_type: Any, _compiler: Any, **_kw: Any) -> str:
    return "JSON"


@compiles(UUID, "sqlite")
def compile_uuid_sqlite(_type: Any, _compiler: Any, **_kw: Any) -> str:
    return "CHAR(36)"


@compiles(ARRAY, "sqlite")
def compile_array_sqlite(_type: Any, _compiler: Any, **_kw: Any) -> str:
    return "JSON"


def _create_engine() -> AsyncEngine:
    db_url = settings.DATABASE_URL
    engine_kwargs: dict[str, Any] = {
        "echo": settings.APP_ENV == "development",
    }

    if db_url.startswith("sqlite"):
        # Ensure directory for SQLite database exists
        if ":///" in db_url:
            raw_path = db_url.split(":///", 1)[1]
            db_file = Path(raw_path)
            if db_file.parent:
                db_file.parent.mkdir(parents=True, exist_ok=True)
        engine_kwargs["connect_args"] = {"check_same_thread": False}
    else:
        engine_kwargs["pool_size"] = settings.DATABASE_POOL_SIZE
        engine_kwargs["max_overflow"] = settings.DATABASE_MAX_OVERFLOW

    return create_async_engine(db_url, **engine_kwargs)


engine: AsyncEngine = _create_engine()


async def init_db() -> None:
    """Create all tables (dev convenience; use Alembic in production)."""
    # Import models so Base.metadata is fully populated
    import app.models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
