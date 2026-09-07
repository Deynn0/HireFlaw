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
    try:
        async with async_session_factory() as session:
            try:
                yield session
                try:
                    await session.commit()
                except Exception:
                    await session.rollback()
            except Exception:
                await session.rollback()
                raise
            finally:
                try:
                    await session.close()
                except Exception:
                    pass
    except Exception:
        yield None
