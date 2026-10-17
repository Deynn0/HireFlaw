"""Taxonomy service — load, index, and query the 3-level skill taxonomy."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

from rapidfuzz import fuzz, process


def _resolve_path(rel_path: str) -> Path:
    candidates = [
        Path(rel_path),
        Path("..") / rel_path,
        Path(__file__).resolve().parents[3] / rel_path,
        Path(__file__).resolve().parents[2] / rel_path,
    ]
    for c in candidates:
        if c.exists():
            return c
    return Path(rel_path)


class TaxonomyService:
    _skills_cache: list[dict[str, Any]] | None = None
    _hierarchy_cache: dict[str, Any] | None = None
    _alias_index: dict[str, dict[str, Any]] | None = None
    _id_index: dict[str, dict[str, Any]] | None = None

    # Staged emerging skills storage (in-memory / mock database store)
    _emerging_skills: list[dict[str, Any]] = [
        {
            "id": "em-001",
            "name": "Mojo",
            "occurrences": 18,
            "first_seen": "2026-09-15T08:30:00Z",
            "suggested_category": "Backend Development",
            "suggested_domain": "Software Engineering",
            "confidence": 0.88,
            "sample_context": "High-performance AI model serving with Mojo programming language and MAX engine.",
            "status": "pending",
        },
        {
            "id": "em-002",
            "name": "vLLM",
            "occurrences": 34,
            "first_seen": "2026-09-18T11:20:00Z",
            "suggested_category": "Generative AI & LLMs",
            "suggested_domain": "Data Science & AI",
            "confidence": 0.94,
            "sample_context": "Deployed low-latency LLM inference endpoints utilizing vLLM PagedAttention and Ray.",
            "status": "pending",
        },
        {
            "id": "em-003",
            "name": "Bun",
            "occurrences": 12,
            "first_seen": "2026-09-20T14:15:00Z",
            "suggested_category": "Backend Development",
            "suggested_domain": "Software Engineering",
            "confidence": 0.82,
            "sample_context": "Migrated Node.js build pipeline to Bun for ultra-fast bundling and package management.",
            "status": "pending",
        },
        {
            "id": "em-004",
            "name": "Polars",
            "occurrences": 26,
            "first_seen": "2026-09-22T09:40:00Z",
            "suggested_category": "Data Engineering & Big Data",
            "suggested_domain": "Data Science & AI",
            "confidence": 0.91,
            "sample_context": "Optimized multi-gigabyte data transformation pipelines using Polars lazy frames in Rust/Python.",
            "status": "pending",
        },
        {
            "id": "em-005",
            "name": "DeepSeek",
            "occurrences": 41,
            "first_seen": "2026-09-25T16:05:00Z",
            "suggested_category": "Generative AI & LLMs",
            "suggested_domain": "Data Science & AI",
            "confidence": 0.95,
            "sample_context": "Fine-tuned DeepSeek-Coder-V2 for internal agentic code generation workflows.",
            "status": "pending",
        },
    ]

    @classmethod
    def load_skills(cls) -> list[dict[str, Any]]:
        """Load flat skills list."""
        if cls._skills_cache is None:
            p = _resolve_path("data/taxonomy/skills.json")
            if p.exists():
                cls._skills_cache = json.loads(p.read_text(encoding="utf-8"))
            else:
                cls._skills_cache = []
            cls._build_indices()
        return cls._skills_cache or []

    @classmethod
    def load_hierarchy(cls) -> dict[str, Any]:
        """Load nested 3-level hierarchy."""
        if cls._hierarchy_cache is None:
            p = _resolve_path("data/taxonomy/skill_hierarchy.json")
            if p.exists():
                cls._hierarchy_cache = json.loads(p.read_text(encoding="utf-8"))
            else:
                cls._hierarchy_cache = {}
        return cls._hierarchy_cache or {}

    @classmethod
    def _build_indices(cls) -> None:
        cls._alias_index = {}
        cls._id_index = {}
        if not cls._skills_cache:
            return

        for s in cls._skills_cache:
            sid = str(s.get("id"))
            cls._id_index[sid] = s

            # Canonical name indexing
            canonical = s.get("name", "").strip()
            if canonical:
                cls._alias_index[canonical.lower()] = s

            # Synonyms & aliases indexing
            for a in s.get("aliases", []):
                a_clean = str(a).strip().lower()
                if a_clean and a_clean not in cls._alias_index:
                    cls._alias_index[a_clean] = s

    @classmethod
    def get_skills(
        cls,
        search: str | None = None,
        domain: str | None = None,
        category: str | None = None,
        page: int = 1,
        page_size: int = 50,
    ) -> dict[str, Any]:
        skills = cls.load_skills()
        filtered = skills

        if domain:
            d_lower = domain.lower()
            filtered = [s for s in filtered if s.get("domain", "").lower() == d_lower]

        if category:
            c_lower = category.lower()
            filtered = [s for s in filtered if s.get("category", "").lower() == c_lower]

        if search:
            q = search.lower().strip()
            matched = []
            for s in filtered:
                name_match = q in s.get("name", "").lower()
                cat_match = q in s.get("category", "").lower()
                dom_match = q in s.get("domain", "").lower()
                alias_match = any(q in str(a).lower() for a in s.get("aliases", []))
                desc_match = q in s.get("description", "").lower()
                if name_match or cat_match or dom_match or alias_match or desc_match:
                    matched.append(s)
            filtered = matched

        total = len(filtered)
        start = (page - 1) * page_size
        end = start + page_size
        paged = filtered[start:end]

        return {
            "items": paged,
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    @classmethod
    def get_skill_by_id(cls, skill_id: str | uuid.UUID) -> dict[str, Any] | None:
        cls.load_skills()
        sid = str(skill_id)
        if cls._id_index and sid in cls._id_index:
            return cls._id_index[sid]
        for s in cls.load_skills():
            if str(s.get("id")) == sid:
                return s
        return None

    @classmethod
    def get_stats(cls) -> dict[str, Any]:
        skills = cls.load_skills()
        hierarchy = cls.load_hierarchy()

        domains = set()
        categories = set()
        total_aliases = 0
        esco_count = 0

        for s in skills:
            if s.get("domain"):
                domains.add(s["domain"])
            if s.get("category"):
                categories.add(s["category"])
            total_aliases += len(s.get("aliases", []))
            if s.get("taxonomy_id"):
                esco_count += 1

        pending_emerging = len([e for e in cls._emerging_skills if e.get("status") == "pending"])

        return {
            "total_skills": len(skills),
            "total_domains": len(domains) or len(hierarchy),
            "total_categories": len(categories),
            "total_aliases": total_aliases,
            "esco_mapped_count": esco_count,
            "esco_coverage_pct": round((esco_count / len(skills) * 100), 1) if skills else 100.0,
            "emerging_pending_count": pending_emerging,
        }

    @classmethod
    def get_hierarchy_tree(cls) -> dict[str, Any]:
        """Return rich nested hierarchy tree with complete skill nodes."""
        skills = cls.load_skills()
        hierarchy = cls.load_hierarchy()

        # Map skills by canonical name for fast lookup
        by_name = {s.get("name"): s for s in skills}

        domains_result = []
        for domain_name, subdomains in hierarchy.items():
            subdomain_nodes = []
            domain_skill_count = 0

            for sub_name, skill_names in subdomains.items():
                nodes = []
                for s_name in skill_names:
                    if s_name in by_name:
                        nodes.append(by_name[s_name])
                    else:
                        # Fallback placeholder if not found
                        nodes.append({
                            "id": str(uuid.uuid5(uuid.NAMESPACE_DNS, s_name)),
                            "name": s_name,
                            "category": sub_name,
                            "domain": domain_name,
                            "aliases": [],
                            "taxonomy_id": "",
                            "description": "",
                        })
                domain_skill_count += len(nodes)
                subdomain_nodes.append({
                    "subdomain": sub_name,
                    "count": len(nodes),
                    "skills": nodes,
                })

            domains_result.append({
                "domain": domain_name,
                "count": domain_skill_count,
                "subdomains": subdomain_nodes,
            })

        return {
            "domains": domains_result,
            "total_skills": len(skills),
            "total_domains": len(domains_result),
        }

    @classmethod
    def match_skill(cls, raw_skill: str) -> dict[str, Any]:
        """Test skill normalization pipeline: Exact -> Alias -> Fuzzy."""
        cls.load_skills()
        cleaned = raw_skill.strip()
        lower = cleaned.lower()

        if not cleaned:
            return {
                "raw": raw_skill,
                "matched": False,
                "confidence": 0.0,
                "strategy": "none",
                "canonical_name": None,
                "skill": None,
            }

        # 1. Exact match on canonical name
        for s in cls._skills_cache or []:
            if s.get("name", "").lower() == lower:
                return {
                    "raw": raw_skill,
                    "matched": True,
                    "confidence": 1.0,
                    "strategy": "exact",
                    "canonical_name": s["name"],
                    "skill": s,
                }

        # 2. Alias lookup
        if cls._alias_index and lower in cls._alias_index:
            matched_node = cls._alias_index[lower]
            return {
                "raw": raw_skill,
                "matched": True,
                "confidence": 0.98,
                "strategy": "alias",
                "canonical_name": matched_node["name"],
                "skill": matched_node,
            }

        # 3. Fuzzy match across all indexed keys
        if cls._alias_index:
            scorer: Any = fuzz.token_sort_ratio
            match_res = process.extractOne(
                lower,
                list(cls._alias_index.keys()),
                scorer=scorer,
            )
            if match_res:
                best_key, score, _ = match_res
                if score >= 75:
                    matched_node = cls._alias_index[best_key]
                    return {
                        "raw": raw_skill,
                        "matched": True,
                        "confidence": round(score / 100, 2),
                        "strategy": "fuzzy",
                        "matched_term": best_key,
                        "canonical_name": matched_node["name"],
                        "skill": matched_node,
                    }

        # No match found - candidate for emerging skill
        return {
            "raw": raw_skill,
            "matched": False,
            "confidence": 0.0,
            "strategy": "unrecognized_emerging",
            "canonical_name": None,
            "skill": None,
        }

    @classmethod
    def get_emerging_skills(cls) -> list[dict[str, Any]]:
        return cls._emerging_skills

    @classmethod
    def approve_emerging_skill(
        cls,
        name: str,
        domain: str = "Software Engineering",
        category: str = "Emerging Tech",
        aliases: list[str] | None = None,
    ) -> dict[str, Any]:
        """Approve an emerging skill and add it to the active taxonomy."""
        cls.load_skills()
        new_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"skill.hireflow.internal/{name}"))
        new_node = {
            "id": new_id,
            "name": name,
            "taxonomy_id": f"esco:S{len(cls._skills_cache or []) + 100:04d}",
            "domain": domain,
            "category": category,
            "aliases": aliases or [],
            "description": f"Newly approved skill in {category}.",
        }
        if cls._skills_cache is None:
            cls._skills_cache = []
        cls._skills_cache.append(new_node)
        cls._build_indices()

        # Update emerging status
        for em in cls._emerging_skills:
            if em.get("name", "").lower() == name.lower():
                em["status"] = "approved"

        return new_node