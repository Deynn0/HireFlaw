"""Taxonomy service — load and cache skill taxonomy."""
import json
from pathlib import Path

class TaxonomyService:
    _cache: dict = {}

    @classmethod
    def load(cls) -> dict:
        if not cls._cache:
            p = Path('data/taxonomy/skills.json')
            if p.exists():
                cls._cache = json.loads(p.read_text())
        return cls._cache