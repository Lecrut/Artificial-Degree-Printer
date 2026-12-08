"""Computes performance metrics (F1, precision, recall) for binary anomaly detection tasks."""
from typing import Any

def calculate_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    """Computes F1 score, precision, and recall for binary classification. Returns a dictionary with keys 'F1_score', 'Precision', 'Recall'. Values are floats in the range [0.0, 1.0]. If the denominator for a metric is zero (e.g. no predicted positives for precision), that metric is returned as 0.0."""
    tp = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1))
    fp = sum((1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1))
    fn = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0))
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0
    return {'F1_score': float(f1), 'Precision': float(precision), 'Recall': float(recall)}
