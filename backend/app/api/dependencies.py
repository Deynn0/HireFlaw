"""FastAPI dependencies — auth, DB sessions, services."""

from typing import AsyncGenerator, Optional

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import APIKeyHeader
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import settings
from app.database.session import async_session_factory

# ── API Key Auth ──────────────────────────────────────────────────────────────
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


async def verify_api_key(api_key: str = Security(api_key_header)) -> str:
    if api_key != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid or missing API key.",
        )
    return api_key


# ── Database Session ──────────────────────────────────────────────────────────
async def get_db() -> AsyncGenerator[Optional[AsyncSession], None]:
    has_yielded = False
    try:
        async with async_session_factory() as session:
            try:
                has_yielded = True
                yield session
                try:
                    await session.commit()
                except Exception:
                    await session.rollback()
            except Exception:
                try:
                    await session.rollback()
                except Exception:
                    pass
                raise
    except Exception as exc:
        if has_yielded:
            # We already yielded; an exception was thrown into this generator from the request.
            # We MUST re-raise so FastAPI/Starlette receives the authentic exception,
            # and we MUST NOT yield again (which causes 'RuntimeError: generator didn't stop after athrow()').
            raise
        import logging
        logging.warning(f"Database session unavailable, continuing with store fallback: {exc}")
        yield None


async def get_db_optional() -> AsyncGenerator[Optional[AsyncSession], None]:
    """Like get_db, but yields None instead of raising 503 when the DB is unavailable.
    Use this only for endpoints that can gracefully degrade without a DB connection
    (e.g. the stats / dashboard endpoint).
    """
    has_yielded = False
    try:
        async with async_session_factory() as session:
            try:
                has_yielded = True
                yield session
                try:
                    await session.commit()
                except Exception:
                    await session.rollback()
            except Exception:
                try:
                    await session.rollback()
                except Exception:
                    pass
                raise
    except Exception:
        if has_yielded:
            raise
        yield None
