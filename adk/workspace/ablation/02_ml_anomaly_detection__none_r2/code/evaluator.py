"""Evaluates anomaly detectors by computing point-wise precision, recall and F1-score from predicted vs. ground-truth anomaly labels, and supports multi-repetition aggregation (mean and standard deviation across seeds)."""
from typing import Optional

def compute_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    """Computes point-wise precision, recall and F1-score for binary anomaly detection. Both y_true and y_pred are lists of binary labels (0 = normal, 1 = anomalous) of equal length, where each position corresponds to one time-step of the telemetry signal. Returns a dict with keys 'precision', 'recall' and 'f1_score', each mapped to a float in [0.0, 1.0]. When no positive predictions are made, precision is 0.0; when no true anomalies exist, recall is 0.0; when both precision and recall are 0.0, f1_score is 0.0. When lists are empty, all three metrics are 0.0. Both lists must be the same length; if they differ the function raises ValueError."""
    if len(y_true) != len(y_pred):
        raise ValueError('y_true and y_pred must have the same length.')
    if len(y_true) == 0:
        return {'precision': 0.0, 'recall': 0.0, 'f1_score': 0.0}
    tp = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 1))
    fp = sum((1 for t, p in zip(y_true, y_pred) if t == 0 and p == 1))
    fn = sum((1 for t, p in zip(y_true, y_pred) if t == 1 and p == 0))
    precision = tp / (tp + fp) if tp + fp > 0 else 0.0
    recall = tp / (tp + fn) if tp + fn > 0 else 0.0
    f1_score = 2.0 * precision * recall / (precision + recall) if precision + recall > 0 else 0.0
    return {'precision': precision, 'recall': recall, 'f1_score': f1_score}

def aggregate_results(all_metrics: list[dict[str, float]]) -> dict[str, float]:
    """Aggregates per-repetition metric dicts into mean and standard deviation. Each element of all_metrics is a dict produced by compute_metrics with keys 'precision', 'recall' and 'f1_score'. Returns a dict with keys 'precision_mean', 'precision_std', 'recall_mean', 'recall_std', 'f1_score_mean', 'f1_score_std', each mapped to a float. Standard deviation is computed with population formula (ddof=0). If all_metrics is empty, every value is 0.0. If all_metrics contains a single element, std values are 0.0."""
    if not all_metrics:
        return {'precision_mean': 0.0, 'precision_std': 0.0, 'recall_mean': 0.0, 'recall_std': 0.0, 'f1_score_mean': 0.0, 'f1_score_std': 0.0}
    result: dict[str, float] = {}
    for key in ('precision', 'recall', 'f1_score'):
        values = [m[key] for m in all_metrics]
        mean = sum(values) / len(values)
        if len(values) == 1:
            std = 0.0
        else:
            variance = sum(((v - mean) ** 2 for v in values)) / len(values)
            std = variance ** 0.5
        result[f'{key}_mean'] = mean
        result[f'{key}_std'] = std
    return result
