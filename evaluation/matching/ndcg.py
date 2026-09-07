"""NDCG@k implementation."""
import math
from typing import List

def dcg(relevances: List[float], k: int) -> float:
    return sum(rel / math.log2(i + 2) for i, rel in enumerate(relevances[:k]))

def ndcg(relevances: List[float], k: int) -> float:
    ideal = dcg(sorted(relevances, reverse=True), k)
    return dcg(relevances, k) / ideal if ideal > 0 else 0.0