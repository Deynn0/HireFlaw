"""Spearman correlation between model scores and human ratings."""
from scipy.stats import spearmanr
from typing import List

def spearman(model_scores: List[float], human_scores: List[float]) -> float:
    corr, _ = spearmanr(model_scores, human_scores)
    return float(corr)