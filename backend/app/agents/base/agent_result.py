"""AgentResult dataclass returned by every agent."""

from dataclasses import dataclass, field
from typing import Any, Dict, Optional


@dataclass
class AgentResult:
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def merge(self, other: "AgentResult") -> "AgentResult":
        """Merge another result's data into this one."""
        merged_data = {**(self.data or {}), **(other.data or {})}
        return AgentResult(
            success=self.success and other.success,
            data=merged_data,
            error=self.error or other.error,
            metadata={**self.metadata, **other.metadata},
        )
