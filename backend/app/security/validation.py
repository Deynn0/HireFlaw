"""File upload validation with pure-Python header signature verification."""

from pathlib import Path
from fastapi import HTTPException, UploadFile, status
from app.config.settings import settings

ALLOWED_EXTENSIONS = {"pdf", "docx", "doc", "txt"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
    "text/plain",
    "application/octet-stream",
}
MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024


def detect_file_type_from_bytes(content: bytes, filename: str = "") -> str:
    """Detect file type safely using file header magic numbers with filename fallback."""
    ext = Path(filename).suffix.lower().lstrip(".")

    # Check magic numbers
    if content.startswith(b"%PDF-"):
        return "pdf"
    if content.startswith(b"PK\x03\x04"):
        # Zip container — docx typically has Word XML signatures
        if b"word/" in content[:4096] or ext == "docx":
            return "docx"
    if content.startswith(b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"):
        # Legacy MS Compound File (doc)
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
    """Validate file size and structure safely without native OS dependencies."""
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum allowed size of {settings.MAX_FILE_SIZE_MB} MB.",
        )
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded resume file is completely empty.",
        )

    file_type = detect_file_type_from_bytes(content, file.filename or "")
    if file_type not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail=f"Unsupported file format: '{file.filename}'. Please upload a PDF, DOCX, or TXT resume.",
        )

    return content