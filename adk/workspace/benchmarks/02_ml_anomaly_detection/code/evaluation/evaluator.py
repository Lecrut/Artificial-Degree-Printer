"""Computes standard binary classification metrics (F1-score, precision, recall) for anomaly detection masks."""
import numpy as np

def evaluate_metrics(y_true: list[int], y_pred: list[int]) -> dict:
    """Calculates precision, recall, and F1-score for anomaly detection."""
    y_true_arr = np.asarray(y_true, dtype=int)
    y_pred_arr = np.asarray(y_pred, dtype=int)
    tp = int(np.sum((y_true_arr == 1) & (y_pred_arr == 1)))
    fp = int(np.sum((y_true_arr == 0) & (y_pred_arr == 1)))
    fn = int(np.sum((y_true_arr == 1) & (y_pred_arr == 0)))
    if tp + fp == 0:
        precision = 0.0
    else:
        precision = tp / (tp + fp)
    if tp + fn == 0:
        recall = 0.0
    else:
        recall = tp / (tp + fn)
    if precision + recall == 0:
        f1_score = 0.0
    else:
        f1_score = 2 * (precision * recall) / (precision + recall)
    return {'precision': float(precision), 'recall': float(recall), 'f1_score': float(f1_score)}
