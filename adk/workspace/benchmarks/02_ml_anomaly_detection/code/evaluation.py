"""Computes binary classification performance metrics for anomaly detection."""

F1_HARMONIC_MEAN_FACTOR: int = 2


def calculate_metrics(predictions: list[int], ground_truth: list[int]) -> dict[str, float]:
    """Calculates detection performance metrics by comparing predicted anomaly labels with ground truth labels.

    Returns a dict with keys 'accuracy', 'precision', 'recall', 'f1_score'.
    """
    n = len(ground_truth)
    tp = 0
    fp = 0
    fn = 0
    tn = 0
    
    for p, g in zip(predictions, ground_truth):
        if p == 1 and g == 1:
            tp += 1
        elif p == 1 and g == 0:
            fp += 1
        elif p == 0 and g == 1:
            fn += 1
        else:
            tn += 1
    
    accuracy = (tp + tn) / n
    
    if tp + fp == 0:
        precision = 0.0
    else:
        precision = tp / (tp + fp)
    
    if tp + fn == 0:
        recall = 0.0
    else:
        recall = tp / (tp + fn)
    
    if precision + recall == 0.0:
        f1_score = 0.0
    else:
        f1_score = F1_HARMONIC_MEAN_FACTOR * precision * recall / (precision + recall)
    
    return {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score
    }
