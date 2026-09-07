"""Async session factory."""

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from app.database.database import engine

async_session_factory: async_sessionmaker[AsyncSession] = async_sessionmaker(
    engine,
    expire_on_commit=False,
    class_=AsyncSession,
)
