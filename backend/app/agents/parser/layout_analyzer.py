"""Layout analyser — detect multi-column and visual structure in resume text."""

import re
from dataclasses import dataclass
from typing import List


@dataclass
class LayoutHint:
    columns: int
    has_table: bool
    line_count: int


class LayoutAnalyzer:
    """Heuristic layout detection for resume formatting."""

    def analyze(self, raw_text: str) -> LayoutHint:
        lines = raw_text.splitlines()
        has_table = self._detect_table(lines)
        columns = self._estimate_columns(lines)
        return LayoutHint(columns=columns, has_table=has_table, line_count=len(lines))

    def _detect_table(self, lines: List[str]) -> bool:
        table_pattern = re.compile(r"\|.+\|")
        return any(table_pattern.search(line) for line in lines)

    def _estimate_columns(self, lines: List[str]) -> int:
        # Heuristic: many short lines side-by-side suggest 2-column layout
        short = sum(1 for ln in lines if 0 < len(ln.strip()) < 40)
        ratio = short / max(len(lines), 1)
        return 2 if ratio > 0.5 else 1
