"""Computes anomaly detection metrics (precision, recall, F1) by comparing predicted anomaly labels against ground-truth positions, handling edge cases such as empty label arrays and zero-variance scenarios."""
from typing import List

def evaluate(y_true: List[int], y_pred: List[int]) -> dict:
    """Computes per-run anomaly detection metrics by comparing binary ground-truth labels against binary predicted labels.

    Args:
        y_true: Binary integer list (1 = anomaly, 0 = normal).
        y_pred: Binary integer list of equal length (1 = anomaly, 0 = normal).

    Returns:
        Dict with keys 'precision', 'recall', 'f1' mapping to floats in [0.0, 1.0].

    Raises:
        ValueError: If lists are empty or have different lengths.
    """
    if len(y_true) == 0 or len(y_pred) == 0:
        raise ValueError('Input lists must be non-empty.')
    if len(y_true) != len(y_pred):
        raise ValueError(f'Length mismatch: y_true has {len(y_true)} elements, y_pred has {len(y_pred)} elements.')
    tp = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1))
    fp = sum((1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1))
    fn = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0))
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0
    return {'precision': precision, 'recall': recall, 'f1': f1}
