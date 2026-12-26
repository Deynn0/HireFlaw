"""File upload validation adapter interfacing with FileSecurityValidator."""

from pathlib import Path

from fastapi import UploadFile

from app.config.settings import settings
from app.security.file_validator import (
    DEFAULT_ALLOWED_EXTENSIONS,
    DEFAULT_ALLOWED_MIME_TYPES,
    FileSecurityValidator,
)

ALLOWED_EXTENSIONS = DEFAULT_ALLOWED_EXTENSIONS
ALLOWED_MIME_TYPES = DEFAULT_ALLOWED_MIME_TYPES
MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


def detect_file_type_from_bytes(content: bytes, filename: str = "") -> str:
    """Detect file type safely using file header magic numbers with filename fallback."""
    ext = Path(filename).suffix.lower().lstrip(".")

    # Check magic numbers
    if content.startswith(b"%PDF-"):
        return "pdf"
    if content.startswith(b"PK\x03\x04"):
        if b"word/" in content[:4096] or ext == "docx":
            return "docx"
    if content.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        return "docx"

    # Check if plain text
    try:
        content[:1024].decode("utf-8")
        if ext in ("txt", "text", "md", ""):
            return "txt"
    except UnicodeDecodeError:
        pass

    if ext in ALLOWED_EXTENSIONS:
        return ext

    return "unknown"


async def validate_resume_file(file: UploadFile) -> bytes:
    """Validate file size, format, signatures, and safety via FileSecurityValidator."""
    content = await file.read()
    filename = file.filename or "resume.pdf"

    # Run comprehensive multi-stage validation
    FileSecurityValidator.validate(
        file_bytes=content,
        filename=filename,
        max_size_bytes=MAX_BYTES,
    )

    return content