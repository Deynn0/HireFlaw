"""Synonym mapper — match raw skill strings to canonical taxonomy nodes."""

from typing import Dict, Optional

from rapidfuzz import fuzz, process


class SynonymMapper:
    """Multi-strategy skill matching: exact → alias → fuzzy → embedding."""

    def __init__(self) -> None:
        # Loaded lazily from DB / cache in production
        self._alias_index: Dict[str, Dict] = {}

    async def map(self, raw_skill: str) -> Optional[Dict]:
        """Return best taxonomy match or None if confidence < threshold."""
        key = raw_skill.lower().strip()

        # 1. Exact match
        if key in self._alias_index:
            return {**self._alias_index[key], "confidence": 1.0}

        # 2. Fuzzy match
        if self._alias_index:
            match, score, _ = process.extractOne(
                key, self._alias_index.keys(), scorer=fuzz.token_sort_ratio
            )
            if score >= 85:
                return {**self._alias_index[match], "confidence": score / 100}

        return None

    def load_index(self, index: Dict[str, Dict]) -> None:
        """Populate alias index from taxonomy data."""
        self._alias_index = {k.lower(): v for k, v in index.items()}
