"""Provides functions to calculate classification metrics (precision, recall, F1) from binary predictions and ground truth labels."""

NEGATIVE_LABEL: int = 0
POSITIVE_LABEL: int = 1
F1_WEIGHT: float = 2.0
ZERO_VALUE: float = 0.0


def calculate_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float]:
    """Calculates precision, recall, and F1 score. Returns a dict with keys 'precision', 'recall', and 'f1'. Each value is a float in [0, 1]. Handles edge cases where the denominator is zero by returning 0.0. Both inputs must be lists of the same length containing binary values (0 or 1)."""
    tp = sum(1 for t, p in zip(y_true, y_pred) if t == POSITIVE_LABEL and p == POSITIVE_LABEL)
    fp = sum(1 for t, p in zip(y_true, y_pred) if t == NEGATIVE_LABEL and p == POSITIVE_LABEL)
    fn = sum(1 for t, p in zip(y_true, y_pred) if t == POSITIVE_LABEL and p == NEGATIVE_LABEL)

    precision_denom = tp + fp
    recall_denom = tp + fn

    precision = float(tp / precision_denom) if precision_denom > 0 else ZERO_VALUE
    recall = float(tp / recall_denom) if recall_denom > 0 else ZERO_VALUE

    f1_denom = precision + recall
    f1 = float(F1_WEIGHT * precision * recall / f1_denom) if f1_denom > 0 else ZERO_VALUE

    return {"precision": precision, "recall": recall, "f1": f1}
