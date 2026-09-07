"""Hierarchy inference — walk the taxonomy graph to find parent skill nodes."""

from typing import Optional


class HierarchyInference:
    """Infer parent node for a matched skill."""

    def __init__(self) -> None:
        self._parent_map: dict = {}

    def infer_parent(self, skill_id: str) -> Optional[str]:
        return self._parent_map.get(skill_id)

    def load_hierarchy(self, parent_map: dict) -> None:
        self._parent_map = parent_map
