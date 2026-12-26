"""API key validation utilities."""
import secrets

from fastapi import HTTPException, status


def validate_key(provided: str, expected: str) -> None:
    if not secrets.compare_digest(provided, expected):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail='Invalid API key.')