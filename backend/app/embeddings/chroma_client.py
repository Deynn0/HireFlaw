"""ChromaDB client factory."""
from functools import lru_cache

import chromadb

from app.config.settings import settings


@lru_cache
def get_chroma_client() -> chromadb.HttpClient:
    return chromadb.HttpClient(host=settings.CHROMA_HOST, port=settings.CHROMA_PORT)