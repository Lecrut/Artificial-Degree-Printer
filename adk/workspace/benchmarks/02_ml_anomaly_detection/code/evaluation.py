"""Computes binary anomaly-detection metrics (F1-score, AUC-ROC, point-adjusted F1) from per-timestep predictions or continuous anomaly scores and ground-truth labels."""
import numpy as np
from scipy.stats import rankdata

_THRESHOLD: float = 0.5


def _standard_f1(predictions: np.ndarray, ground_truth: np.ndarray) -> float:
    """Computes standard F1 score (Dice coefficient) on binary arrays."""
    tp: int = int(np.sum((predictions == 1) & (ground_truth == 1)))
    fp: int = int(np.sum((predictions == 1) & (ground_truth == 0)))
    fn: int = int(np.sum((predictions == 0) & (ground_truth == 1)))
    if tp == 0 and fp == 0 and fn == 0:
        return 1.0
    if tp == 0:
        return 0.0
    return 2.0 * tp / (2.0 * tp + fp + fn)


def _pa_f1(pred: np.ndarray, truth: np.ndarray) -> float:
    """Computes point-adjusted F1 score between binary prediction and ground-truth arrays of equal length.

    For each contiguous anomaly segment in truth, if at least one point
    inside that segment is predicted as anomaly (1), all points in that
    segment are promoted to predicted anomaly (1).  Then computes standard
    F1 on the adjusted predictions.  Returns a float in [0.0, 1.0].
    """
    truth_arr: np.ndarray = np.asarray(truth)
    pred_arr: np.ndarray = np.asarray(pred)
    n: int = len(truth_arr)
    anomaly_indices: np.ndarray = np.where(truth_arr == 1)[0]
    if len(anomaly_indices) == 0:
        return 1.0 if np.sum(pred_arr == 1) == 0 else 0.0
    adjusted_pred: np.ndarray = pred_arr.copy()
    i: int = 0
    while i < n:
        if truth_arr[i] == 1:
            seg_start: int = i
            while i < n and truth_arr[i] == 1:
                i += 1
            seg_end: int = i
            segment: np.ndarray = slice(seg_start, seg_end)
            if np.any(pred_arr[segment] == 1):
                adjusted_pred[segment] = 1
        else:
            i += 1
    return _standard_f1(adjusted_pred, truth_arr)


def compute_metrics(predictions: np.ndarray, ground_truth: np.ndarray) -> dict:
    """Computes three anomaly-detection metrics from per-timestep labels on a single signal.

    predictions is a numpy array of shape (N_SIGNAL_LENGTH,); it may contain
    binary values in {0, 1} or continuous anomaly scores.  ground_truth is
    a numpy array of the same shape with values in {0, 1}.

    Continuous predictions are binarised at a fixed threshold of 0.5 for
    F1 and point-adjusted F1.  AUC-ROC is computed via the rank-based
    Mann-Whitney U statistic.

    Returns:
        dict with keys 'f1_score', 'auc_roc', 'point_adjusted_f1'.
    """
    predictions = np.asarray(predictions, dtype=np.float64)
    ground_truth = np.asarray(ground_truth, dtype=np.int32)
    if predictions.shape[0] != ground_truth.shape[0]:
        raise ValueError(
            f'predictions and ground_truth must have the same length, '
            f'got {predictions.shape[0]} and {ground_truth.shape[0]}'
        )
    binarised = (predictions >= _THRESHOLD).astype(np.int32)
    f1_score: float = _standard_f1(binarised, ground_truth)
    point_adjusted_f1: float = _pa_f1(binarised, ground_truth)
    n_pos: int = int(np.sum(ground_truth == 1))
    n_neg: int = int(np.sum(ground_truth == 0))
    if n_pos == 0 or n_neg == 0:
        auc_roc: float = 0.5
    else:
        ranks: np.ndarray = rankdata(predictions)
        rank_sum_pos: float = float(np.sum(ranks[ground_truth == 1]))
        u_statistic: float = rank_sum_pos - n_pos * (n_pos + 1.0) / 2.0
        auc_roc = float(u_statistic / (n_pos * n_neg))
        auc_roc = max(0.0, min(1.0, auc_roc))
    return {'f1_score': f1_score, 'auc_roc': auc_roc, 'point_adjusted_f1': point_adjusted_f1}
