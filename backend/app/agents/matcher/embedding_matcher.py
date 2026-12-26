
"""Embedding-based semantic similarity scorer.

Compares candidate summaries with job descriptions
using embeddings and cosine similarity.
"""

import asyncio
import math
from typing import Any, Dict, Optional


class EmbeddingMatcher:
    """Calculate semantic similarity between candidate and job."""

    DEFAULT_SCORE = 0.5
    MIN_SCORE = 0.0
    MAX_SCORE = 1.0

    def __init__(
        self,
        embedding_service: Optional[Any],
        timeout: float = 30.0,
    ) -> None:
        if timeout <= 0 or not math.isfinite(timeout):
            raise ValueError("timeout must be a positive finite number")

        self._svc = embedding_service
        self._timeout = timeout

    async def score(
        self,
        candidate: Dict[str, Any],
        job: Dict[str, Any],
    ) -> float:
        """Return cosine similarity between candidate and job."""

        # 1. Validate input dictionaries
        if not isinstance(candidate, dict) or not isinstance(job, dict):
            return self.DEFAULT_SCORE

        # 2. Check embedding service availability
        if self._svc is None:
            return self.DEFAULT_SCORE

        if not callable(getattr(self._svc, "embed_text", None)):
            return self.DEFAULT_SCORE

        if not callable(getattr(self._svc, "cosine_similarity", None)):
            return self.DEFAULT_SCORE

        # 3. Extract and validate text
        candidate_text = self._get_text(candidate, "summary")
        job_text = self._get_text(job, "description")

        if not candidate_text or not job_text:
            return self.DEFAULT_SCORE

        try:
            # 4. Generate embeddings with timeout
            candidate_embedding, job_embedding = await asyncio.wait_for(
                asyncio.gather(
                    self._svc.embed_text(candidate_text),
                    self._svc.embed_text(job_text),
                ),
                timeout=self._timeout,
            )

            # 5. Validate generated embeddings
            if not self._valid_embedding(candidate_embedding):
                return self.DEFAULT_SCORE

            if not self._valid_embedding(job_embedding):
                return self.DEFAULT_SCORE

            # 6. Check embedding dimensions
            if len(candidate_embedding) != len(job_embedding):
                return self.DEFAULT_SCORE

            # 7. Calculate cosine similarity
            similarity = self._svc.cosine_similarity(
                candidate_embedding,
                job_embedding,
            )

            # Support both synchronous and asynchronous services
            if asyncio.iscoroutine(similarity):
                similarity = await asyncio.wait_for(
                    similarity,
                    timeout=self._timeout,
                )

            # 8. Validate similarity result
            if isinstance(similarity, bool):
                return self.DEFAULT_SCORE

            score = float(similarity)

            if not math.isfinite(score):
                return self.DEFAULT_SCORE

            # 9. Clamp floating-point rounding errors
            return max(self.MIN_SCORE, min(self.MAX_SCORE, score))

        except (asyncio.TimeoutError, TimeoutError):
            return self.DEFAULT_SCORE

        except asyncio.CancelledError:
            raise

        except Exception:
            # Fallback if embedding provider or similarity calculation fails
            return self.DEFAULT_SCORE

    @staticmethod
    def _get_text(data: Dict[str, Any], key: str) -> str:
        """Extract and normalize text safely."""

        value = data.get(key)

        if not isinstance(value, str):
            return ""

        return value.strip()

    @staticmethod
    def _valid_embedding(embedding: Any) -> bool:
        """Check whether an embedding is a valid numeric vector."""

        if embedding is None:
            return False

        # Convert common vector types, such as NumPy arrays
        try:
            if hasattr(embedding, "tolist"):
                embedding = embedding.tolist()

            if not isinstance(embedding, (list, tuple)):
                return False

            if len(embedding) == 0:
                return False

            for value in embedding:
                if isinstance(value, bool):
                    return False

                if not isinstance(value, (int, float)):
                    return False

                if not math.isfinite(value):
                    return False

            # A zero vector cannot produce meaningful cosine similarity
            if all(value == 0 for value in embedding):
                return False

            return True

        except (TypeError, ValueError, OverflowError):
            return False
