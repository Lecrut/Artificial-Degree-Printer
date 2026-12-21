"""Computes anomaly detection metrics (F1-score at the optimal threshold, AUC-PR, precision, and recall at that threshold) from binary ground-truth labels and continuous detector scores following the higher-is-more-anomalous convention."""
import numpy as np
from sklearn.metrics import precision_recall_curve, average_precision_score


def compute_metrics(y_true: np.ndarray, y_scores: np.ndarray) -> dict[str, float]:
    """Computes four anomaly-detection metrics from binary ground-truth labels and continuous anomaly scores, returning them in a single dict.

    All detectors follow the convention that higher score values indicate stronger evidence of anomaly. A sample is predicted anomalous when y_scores[i] >= threshold.

    Parameters:
      y_true – 1-D integer array of shape (n_samples,) with binary labels: 0 for normal, 1 for anomalous.
      y_scores – 1-D float array of shape (n_samples,) of continuous anomaly scores.

    Returns:
      A dict with keys 'f1', 'auc_pr', 'precision', 'recall'.
    """
    if len(y_true) == 0:
        return {"f1": 0.0, "auc_pr": 0.0, "precision": 0.0, "recall": 0.0}

    prec, rec, thresholds = precision_recall_curve(y_true, y_scores)
    auc_pr = float(average_precision_score(y_true, y_scores))

    # prec[:-1] and rec[:-1] align with thresholds (len = len(thresholds))
    f1_scores = np.where(
        (prec[:-1] + rec[:-1]) > 0,
        2.0 * prec[:-1] * rec[:-1] / (prec[:-1] + rec[:-1]),
        0.0,
    )

    best_idx = int(np.argmax(f1_scores))
    best_f1 = float(f1_scores[best_idx])
    best_precision = float(prec[best_idx])
    best_recall = float(rec[best_idx])

    return {
        "f1": best_f1,
        "auc_pr": auc_pr,
        "precision": best_precision,
        "recall": best_recall,
    }
