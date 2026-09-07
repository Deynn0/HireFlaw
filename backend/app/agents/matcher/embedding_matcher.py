"""Embedding-based semantic similarity scorer."""

from typing import Any, Dict


class EmbeddingMatcher:
    def __init__(self, embedding_service: Any) -> None:
        self._svc = embedding_service

    async def score(self, candidate: Dict[str, Any], job: Dict[str, Any]) -> float:
        """Return cosine similarity between candidate and job embeddings."""
        if self._svc is None:
            return 0.5  # fallback when service unavailable
        c_emb = await self._svc.embed_text(candidate.get("summary", ""))
        j_emb = await self._svc.embed_text(job.get("description", ""))
        return float(self._svc.cosine_similarity(c_emb, j_emb))
