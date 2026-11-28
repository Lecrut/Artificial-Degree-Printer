"""Computes precision, recall, and F1-score from ground truth and predicted anomaly masks."""
import numpy as np
TWO: float = 2.0

def compute_metrics(gt_mask: np.ndarray, pred_mask: np.ndarray) -> dict[str, float]:
    """Computes precision, recall, and F1-score for anomaly detection evaluation.

    Takes a ground truth binary mask and a predicted binary mask. Ensures both inputs are 1D boolean arrays by flattening them if necessary and casting non-boolean values (treated as True if != 0) to bool.

    Args:
        gt_mask: Ground truth binary mask. Elements are treated as anomalies if non-zero.
        pred_mask: Predicted binary mask. Elements are treated as predicted anomalies if non-zero.

    Returns:
        A dictionary with keys 'precision', 'recall', and 'f1_score' (all floats in [0, 1]).
        - precision: TP / (TP + FP). Returns 0.0 if no positive predictions (TP+FP is 0).
        - recall: TP / (TP + FN). Returns 0.0 if no true anomalies exist (TP+FN is 0).
        - f1_score: Harmonic mean of precision and recall. Returns 0.0 if both precision and recall are 0."""
    gt_flat = np.asarray(gt_mask).flatten()
    pred_flat = np.asarray(pred_mask).flatten()
    min_len: int = min(len(gt_flat), len(pred_flat))
    gt_bool: np.ndarray = gt_flat[:min_len] != 0
    pred_bool: np.ndarray = pred_flat[:min_len] != 0
    true_positives: int = int(np.sum(gt_bool & pred_bool))
    false_positives: int = int(np.sum(~gt_bool & pred_bool))
    false_negatives: int = int(np.sum(gt_bool & ~pred_bool))
    if true_positives + false_positives == 0:
        precision: float = 0.0
    else:
        precision = float(true_positives) / (true_positives + false_positives)
    if true_positives + false_negatives == 0:
        recall: float = 0.0
    else:
        recall = float(true_positives) / (true_positives + false_negatives)
    if precision == 0.0 and recall == 0.0:
        f1_score: float = 0.0
    else:
        f1_score = TWO * precision * recall / (precision + recall)
    return {'precision': precision, 'recall': recall, 'f1_score': f1_score}
