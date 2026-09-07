"""Field-level F1 computation for resume parsing evaluation."""
from typing import Any, Dict

def compute_f1(pred: Any, gold: Any) -> Dict[str, float]:
    if isinstance(pred, list) and isinstance(gold, list):
        pred_set, gold_set = set(str(x).lower() for x in pred), set(str(x).lower() for x in gold)
        tp = len(pred_set & gold_set)
        precision = tp / len(pred_set) if pred_set else 0.0
        recall = tp / len(gold_set) if gold_set else 0.0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
        return {'precision': precision, 'recall': recall, 'f1': f1}
    match = str(pred).lower().strip() == str(gold).lower().strip()
    return {'precision': float(match), 'recall': float(match), 'f1': float(match)}