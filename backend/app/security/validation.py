"""File upload validation."""
import magic
from fastapi import HTTPException, UploadFile, status
from app.config.settings import settings

ALLOWED_MIME_TYPES = {'application/pdf', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', 'text/plain'}
MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024

async def validate_resume_file(file: UploadFile) -> bytes:
    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=f'File exceeds {settings.MAX_FILE_SIZE_MB} MB.')
    mime = magic.from_buffer(content[:2048], mime=True)
    if mime not in ALLOWED_MIME_TYPES:
        raise HTTPException(status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE, detail=f'Unsupported file type: {mime}')
    return content