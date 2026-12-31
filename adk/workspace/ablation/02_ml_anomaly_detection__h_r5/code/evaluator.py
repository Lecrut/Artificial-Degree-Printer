"""Compute point-wise anomaly-detection metrics (F1-score, precision, recall, AUROC) by comparing predicted binary anomaly labels against the ground-truth mask and return them as a flat dictionary."""
from typing import Optional
import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score

def compute_metrics(y_true: np.ndarray, y_pred: np.ndarray, y_scores: Optional[np.ndarray]=None) -> dict:
    """Compute point-wise anomaly-detection metrics by comparing predicted binary anomaly labels against the ground-truth mask.

    Parameters:
      y_true: 1-D array of shape (n_samples,) with binary ground-truth labels (0 = normal, 1 = anomaly).
      y_pred: 1-D array of the same shape as y_true with binary predicted labels (0 or 1).
      y_scores: Optional 1-D array of the same shape with continuous anomaly scores (e.g. output of predict_scores) used for AUROC computation. If None, the key 'auroc' is set to 0.0.

    Returns:
      A dict with exactly four keys:
        'f1_score' — float in [0, 1], the harmonic mean of precision and recall.
        'precision' — float in [0, 1], the fraction of predicted anomalies that are true anomalies.
        'recall' — float in [0, 1], the fraction of true anomalies that are correctly predicted.
        'auroc' — float in [0, 1], the area under the ROC curve; 0.0 if y_scores is not provided.
      Every value is a Python float.

    Edge cases:
      - If y_true is all zeros (no anomalies in the sample), precision is 0.0 (zero_division policy), recall is 0.0, f1_score is 0.0, and auroc is 0.0 (undefined with a single class).
      - If y_true contains both classes but y_pred is all zeros, precision is 0.0, recall is 0.0, f1_score is 0.0; auroc is computed normally if y_scores is provided.
      - If y_true and y_pred have different lengths, a ValueError is raised.
      - Input arrays are flattened to 1-D before computation (ravel)."""
    y_true = np.asarray(y_true).ravel()
    y_pred = np.asarray(y_pred).ravel()
    if y_true.shape[0] != y_pred.shape[0]:
        raise ValueError(f'y_true and y_pred must have the same length, got {y_true.shape[0]} and {y_pred.shape[0]}')
    precision = float(precision_score(y_true, y_pred, zero_division=0.0))
    recall = float(recall_score(y_true, y_pred, zero_division=0.0))
    f1 = float(f1_score(y_true, y_pred, zero_division=0.0))
    if y_scores is None:
        auroc = 0.0
    else:
        y_scores = np.asarray(y_scores).ravel()
        if len(np.unique(y_true)) < 2:
            auroc = 0.0
        else:
            auroc = float(roc_auc_score(y_true, y_scores))
    return {'f1_score': f1, 'precision': precision, 'recall': recall, 'auroc': auroc}
