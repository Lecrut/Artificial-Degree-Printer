"""Computes standard anomaly detection evaluation metrics including F1, precision, recall, and AUC."""
from sklearn.metrics import roc_auc_score, f1_score, precision_score, recall_score
import numpy as np

AUC_SINGLE_CLASS: float = 0.5

def compute_metrics(true_labels: list[int], pred_labels: list[int]) -> dict:
    """Computes classification metrics by comparing ground-truth binary labels with predicted binary labels.

    Args:
        true_labels: A list of ground-truth integers (0 for normal, 1 for anomaly) of length N.
        pred_labels: A list of predicted integers (0 for normal, 1 for anomaly) of length N.

    Returns:
        A dictionary with string keys 'f1', 'precision', 'recall', and 'auc', each mapping to a float representing the computed metric. If the data contains only one class, AUC is defined as 0.5 to indicate non-separability."""
    true = np.array(true_labels)
    pred = np.array(pred_labels)

    f1 = f1_score(true, pred, zero_division=0)
    precision = precision_score(true, pred, zero_division=0)
    recall = recall_score(true, pred, zero_division=0)

    if np.unique(true).size == 1:
        auc = AUC_SINGLE_CLASS
    else:
        auc = roc_auc_score(true, pred)

    return {
        "f1": float(f1),
        "precision": float(precision),
        "recall": float(recall),
        "auc": float(auc)
    }
