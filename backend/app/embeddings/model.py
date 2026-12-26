"""Singleton embedding model loader."""
from functools import lru_cache

from app.config.settings import settings
from app.embeddings.embedding_service import EmbeddingService


@lru_cache
def get_embedding_service() -> EmbeddingService:
    return EmbeddingService(model_name=settings.EMBEDDING_MODEL, device=settings.EMBEDDING_DEVICE)