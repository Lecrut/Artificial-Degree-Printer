"""Calculates binary detection metrics by comparing model predictions against ground truth labels."""
from typing import Dict, List
POSITIVE_THRESHOLD: float = 1.0
POSITIVE_LABEL: float = 1.0
F1_FACTOR: float = 2.0

def calculate_metrics(predictions: List[int], ground_truth: List[int]) -> Dict[str, float]:
    """Computes detection metrics for binary anomaly classification.

    Args:
        predictions: A list of integers representing detector outputs, where 1 indicates an anomaly detected and 0 indicates no anomaly.
        ground_truth: A list of integers representing true labels, where 1 indicates an anomaly present and 0 indicates no anomaly.

    Returns:
        A dictionary with the following keys:
        - 'F1_score' (float): The F1 score, 0.0 if no positive predictions or ground truth exist.
        - 'Sensitivity' (float): The true positive rate, 0.0 if there are no actual positives.
        - 'False_Positive_Rate' (float): The false positive rate, 0.0 if there are no actual negatives.

    Raises:
        ValueError: If the lengths of predictions and ground_truth do not match."""
    if len(predictions) != len(ground_truth):
        raise ValueError(f'Lengths do not match: predictions={len(predictions)}, ground_truth={len(ground_truth)}')
    if not predictions:
        return {'F1_score': 0.0, 'Sensitivity': 0.0, 'False_Positive_Rate': 0.0}
    tp = 0
    fp = 0
    tn = 0
    fn = 0
    for pred, gt in zip(predictions, ground_truth):
        pred_is_pos = pred >= POSITIVE_THRESHOLD
        gt_is_pos = gt == POSITIVE_LABEL
        if pred_is_pos and gt_is_pos:
            tp += 1
        elif pred_is_pos and (not gt_is_pos):
            fp += 1
        elif not pred_is_pos and gt_is_pos:
            fn += 1
        else:
            tn += 1
    if tp + fn > 0:
        sensitivity = tp / (tp + fn)
    else:
        sensitivity = 0.0
    if fp + tn > 0:
        fpr = fp / (fp + tn)
    else:
        fpr = 0.0
    if tp + fp > 0:
        precision = tp / (tp + fp)
    else:
        precision = 0.0
    if precision + sensitivity > 0:
        f1_score = F1_FACTOR * precision * sensitivity / (precision + sensitivity)
    else:
        f1_score = 0.0
    return {'F1_score': f1_score, 'Sensitivity': sensitivity, 'False_Positive_Rate': fpr}
