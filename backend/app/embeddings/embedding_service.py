"""Embedding service — encode text and compute similarity."""
import asyncio
from typing import List
import numpy as np

class EmbeddingService:
    def __init__(self, model_name: str, device: str = 'cpu') -> None:
        self._model_name = model_name
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self._model_name)

    async def embed_text(self, text: str) -> List[float]:
        return await asyncio.to_thread(self._encode, text)

    def _encode(self, text: str) -> List[float]:
        self._load()
        return self._model.encode(text, normalize_embeddings=True).tolist()

    def cosine_similarity(self, a: List[float], b: List[float]) -> float:
        va, vb = np.array(a), np.array(b)
        return float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb) + 1e-8))