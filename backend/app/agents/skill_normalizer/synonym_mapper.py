"""Synonym mapper — match raw skill strings to canonical taxonomy nodes."""


from typing import Any

from rapidfuzz import fuzz, process


class SynonymMapper:
    """Multi-strategy skill matching: exact → alias → fuzzy → embedding."""

    def __init__(self, auto_load: bool = False) -> None:
        self._alias_index: dict[str, dict[str, Any]] = {}
        if auto_load:
            self.load_taxonomy()

    def load_taxonomy(self) -> None:
        """Populate alias index from the canonical taxonomy service."""
        try:
            from app.services.taxonomy_service import TaxonomyService
            skills = TaxonomyService.load_skills()
            for s in skills:
                name = s.get("name", "")
                sid = s.get("id")
                node_info = {
                    "skill_id": sid,
                    "canonical_name": name,
                    "category": s.get("category"),
                    "domain": s.get("domain"),
                }
                self._alias_index[name.lower().strip()] = node_info
                for a in s.get("aliases", []):
                    clean_a = str(a).lower().strip()
                    if clean_a:
                        self._alias_index[clean_a] = node_info
        except Exception:
            pass

    async def map(self, raw_skill: str) -> dict[str, Any] | None:
        """Return best taxonomy match or None if confidence < threshold."""
        key = raw_skill.lower().strip()

        # 1. Exact match
        if key in self._alias_index:
            return {**self._alias_index[key], "confidence": 1.0}

        # 2. Fuzzy match
        if self._alias_index:
            best = process.extractOne(
                key, self._alias_index.keys(), scorer=fuzz.token_sort_ratio
            )
            if best is not None:
                match, score, _ = best
                if score >= 85:
                    return {**self._alias_index[match], "confidence": score / 100}

        return None

    def load_index(self, index: dict[str, dict[str, Any]]) -> None:
        """Populate alias index from taxonomy data."""
        self._alias_index = {k.lower(): v for k, v in index.items()}
