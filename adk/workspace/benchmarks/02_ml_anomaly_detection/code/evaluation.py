"""Provides metrics for evaluating anomaly detection performance against ground truth labels."""
from typing import Sequence

import numpy as np
from sklearn.metrics import roc_auc_score

# Threshold for converting continuous scores to binary predictions
THRESHOLD: float = 0.5
# Number of classes in the binary problem
N_CLASSES: int = 2
# Factor for the harmonic mean in F1 score calculation
F1_FACTOR: int = 2
# Number of unique values that define a binary set of predictions
N_BINARY_VALUES: int = 2


def evaluate_predictions(y_true: Sequence[int], y_pred: Sequence[float]) -> dict:
    """Evaluates detection performance by comparing binary ground-truth labels against continuous or binary prediction scores. The input `y_true` is a sequence of integers where 1 indicates an anomaly and 0 indicates normal. The input `y_pred` is a sequence of floats representing anomaly scores (higher indicates more anomalous) or binary labels (0 or 1). The function returns a dictionary with exactly four keys: `f1_score`, `precision`, `recall` (all floats in [0.0, 1.0]) and `auc_roc` (float in [0.0, 1.0]). The first three metrics are calculated by thresholding `y_pred` at 0.5 to obtain binary predictions. If `y_true` contains no anomalies (all zeros), `f1_score`, `precision`, and `recall` are returned as 1.0. `auc_roc` is the area under the Receiver Operating Characteristic curve. In the case of a binary `y_pred`, the AUC is approximated by the single operating point at threshold 0.5. If the predictions are perfectly ordered, the AUC approaches 1.0; if they are perfectly inverted, it approaches 0.0. The sequences `y_true` and `y_pred` must have the same length, otherwise a ValueError is raised."""
    if len(y_true) != len(y_pred):
        raise ValueError("y_true and y_pred must have the same length")
    
    y_true_arr = np.array(y_true, dtype=int)
    y_pred_arr = np.array(y_pred, dtype=float)
    
    if np.sum(y_true_arr) == 0:
        return {
            "f1_score": 1.0,
            "precision": 1.0,
            "recall": 1.0,
            "auc_roc": 1.0
        }

    y_pred_binary = (y_pred_arr >= THRESHOLD).astype(int)
    
    tp = np.sum((y_pred_binary == 1) & (y_true_arr == 1))
    fp = np.sum((y_pred_binary == 1) & (y_true_arr == 0))
    fn = np.sum((y_pred_binary == 0) & (y_true_arr == 1))
    
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1_score = F1_FACTOR * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    if len(np.unique(y_pred_arr)) == N_BINARY_VALUES:
        tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        fpr = fp / (fp + np.sum(y_true_arr == 0)) if (fp + np.sum(y_true_arr == 0)) > 0 else 0.0
        auc_roc = THRESHOLD * (tpr + fpr)
    else:
        try:
            auc_roc = float(roc_auc_score(y_true_arr, y_pred_arr))
        except ValueError:
            auc_roc = THRESHOLD

    return {
        "f1_score": float(f1_score),
        "precision": float(precision),
        "recall": float(recall),
        "auc_roc": float(auc_roc)
    }
