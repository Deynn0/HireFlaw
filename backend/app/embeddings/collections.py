"""ChromaDB collection helpers."""
from app.embeddings.chroma_client import get_chroma_client
from app.config.settings import settings

def get_resume_collection():
    return get_chroma_client().get_or_create_collection(settings.CHROMA_COLLECTION_RESUMES)

def get_job_collection():
    return get_chroma_client().get_or_create_collection(settings.CHROMA_COLLECTION_JOBS)