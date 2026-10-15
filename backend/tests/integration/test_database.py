"""Integration tests for database connectivity."""
import pytest

from app.database.session import async_session_factory


@pytest.mark.asyncio
async def test_session_factory_creates_distinct_sessions() -> None:
    """Verify that async_session_factory returns independent session instances."""
    async with async_session_factory() as s1:
        async with async_session_factory() as s2:
            assert s1 is not s2
            assert s1.sync_session is not s2.sync_session


@pytest.mark.asyncio
async def test_session_lifecycle_and_is_active() -> None:
    """Verify session lifecycle and why is_active behaves as it does."""
    session = async_session_factory()

    # Before entering context: session is ready to autobegin
    assert session.is_active is True

    async with session:
        # Inside context
        assert session.is_active is True

    # After exiting context (closed):
    # is_active checks if not in partial rollback state (i.e. _transaction is None or active).
    # Since closing resets _transaction to None, session.is_active is still True.
    assert session.is_active is True
    assert session.is_active is not None
    # Correct check for whether a transaction is open:
    assert session.in_transaction() is False