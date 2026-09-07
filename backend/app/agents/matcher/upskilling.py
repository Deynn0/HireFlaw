"""Upskilling recommendations for identified skill gaps."""

from typing import Any, Dict, List

# Placeholder resource map — in production this would be fetched from an external API
RESOURCE_MAP: Dict[str, List[Dict[str, str]]] = {
    "python": [
        {"title": "Python for Everybody", "url": "https://www.coursera.org/specializations/python", "provider": "Coursera"},
    ],
    "kubernetes": [
        {"title": "Kubernetes Fundamentals", "url": "https://training.linuxfoundation.org/", "provider": "Linux Foundation"},
    ],
}


class UpskillingRecommender:
    def get_resources(self, skill_name: str) -> List[Dict[str, str]]:
        return RESOURCE_MAP.get(skill_name.lower(), [
            {"title": f"Learn {skill_name}", "url": f"https://www.google.com/search?q=learn+{skill_name}", "provider": "Google"},
        ])

    def recommend(self, gaps: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return [
            {"skill": g["skill_id"], "resources": self.get_resources(g.get("canonical_name", g["skill_id"]))}
            for g in gaps
        ]
