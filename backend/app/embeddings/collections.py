"""ChromaDB collection helpers."""
from typing import Any

from app.config.settings import settings
from app.embeddings.chroma_client import get_chroma_client


def get_resume_collection() -> Any:
    return get_chroma_client().get_or_create_collection(settings.CHROMA_COLLECTION_RESUMES)

def get_job_collection() -> Any:
    return get_chroma_client().get_or_create_collection(settings.CHROMA_COLLECTION_JOBS)