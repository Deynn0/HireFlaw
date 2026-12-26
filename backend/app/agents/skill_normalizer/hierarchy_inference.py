"""Hierarchy inference — walk the taxonomy graph to find parent skill nodes."""



from typing import Any


class HierarchyInference:
    """Infer parent node for a matched skill."""

    def __init__(self) -> None:
        self._parent_map: dict[str, Any] = {}

    def infer_parent(self, skill_id: str) -> str | None:
        val = self._parent_map.get(skill_id)
        return str(val) if val is not None else None

    def load_hierarchy(self, parent_map: dict[str, Any]) -> None:
        self._parent_map = parent_map
