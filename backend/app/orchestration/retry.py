"""Exponential backoff retry decorator for agent nodes."""

import asyncio
import functools
from typing import Callable, Type

import structlog

logger = structlog.get_logger(__name__)


def with_retry(max_attempts: int = 3, backoff_base: float = 2.0, exceptions: tuple[Type[Exception], ...] = (Exception,)):
    """Decorator: retry an async function with exponential backoff."""
    def decorator(fn: Callable):
        @functools.wraps(fn)
        async def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return await fn(*args, **kwargs)
                except exceptions as exc:
                    if attempt == max_attempts:
                        raise
                    wait = backoff_base ** attempt
                    logger.warning("retry_attempt", fn=fn.__name__, attempt=attempt, wait=wait, error=str(exc))
                    await asyncio.sleep(wait)
        return wrapper
    return decorator
