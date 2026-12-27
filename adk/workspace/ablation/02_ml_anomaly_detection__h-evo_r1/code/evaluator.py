"""Compute anomaly detection metrics (AUROC, AUPRC, precision, recall, F1) and aggregate results across repetitions and experimental settings, using a fixed internal binarisation threshold of 0.5."""
import math
from collections import defaultdict

import numpy as np
from sklearn.metrics import roc_auc_score, average_precision_score, precision_score, recall_score, f1_score

BINARIZATION_THRESHOLD: float = 0.5


def evaluate(scores: np.ndarray, labels: np.ndarray) -> dict:
    """Compute five detection metrics from continuous anomaly scores and binary ground-truth labels.

    Returns a dict with keys 'auroc', 'auprc', 'precision', 'recall', 'f1_score'.
    Precision, recall and F1 use BINARIZATION_THRESHOLD for binarisation.
    Single-class or empty inputs yield float('nan') for all metrics.
    """
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels, dtype=int)
    nan_result = {
        'auroc': float('nan'),
        'auprc': float('nan'),
        'precision': float('nan'),
        'recall': float('nan'),
        'f1_score': float('nan'),
    }
    if len(labels) == 0:
        return nan_result
    unique_labels = np.unique(labels)
    if len(unique_labels) < 2:
        return nan_result
    auroc = float(roc_auc_score(labels, scores))
    auprc = float(average_precision_score(labels, scores))
    pred = (scores >= BINARIZATION_THRESHOLD).astype(int)
    precision = float(precision_score(labels, pred, zero_division=0))
    recall = float(recall_score(labels, pred, zero_division=0))
    f1 = float(f1_score(labels, pred, zero_division=0))
    return {'auroc': auroc, 'auprc': auprc, 'precision': precision, 'recall': recall, 'f1_score': f1}


def _compute_mean_std(values: list[float]) -> tuple[float, float]:
    """Compute mean and sample std (ddof=1); propagate NaN if any value is NaN."""
    if any(math.isnan(v) for v in values):
        return float('nan'), float('nan')
    mean_val = sum(values) / len(values)
    if len(values) > 1:
        variance = sum((v - mean_val) ** 2 for v in values) / (len(values) - 1)
        std = math.sqrt(variance)
    else:
        std = 0.0
    return mean_val, std


def aggregate_results(rows: list[dict], metrics: list[str]) -> list[dict]:
    """Aggregate per-repetition result dicts into summary rows grouped by method and setting.

    The metrics parameter is accepted for interface consistency but does not
    filter rows. Each input dict must have keys 'method', 'metric', 'value',
    and optionally 'setting'. For every (method, metric) pair the output
    includes per-setting rows and one aggregate row with setting='' across
    all settings. NaN values in a group propagate to NaN mean and std_dev.
    """
    if not rows:
        return []
    per_setting: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    aggregate: dict[tuple[str, str], list[float]] = defaultdict(list)
    for row in rows:
        method = str(row['method'])
        metric = str(row['metric'])
        setting = str(row.get('setting', ''))
        value = float(row['value'])
        per_setting[(method, metric, setting)].append(value)
        aggregate[(method, metric)].append(value)

    results: list[dict] = []

    # Per-setting rows
    for key in sorted(per_setting.keys()):
        method, metric, setting = key
        values = per_setting[key]
        mean_val, std_val = _compute_mean_std(values)
        results.append({
            'method': method,
            'metric': metric,
            'setting': setting,
            'value': mean_val,
            'std_dev': std_val,
            'n_runs': len(values),
        })

    # Aggregate across all settings for each (method, metric) pair
    for key in sorted(aggregate.keys()):
        method, metric = key
        values = aggregate[key]
        mean_val, std_val = _compute_mean_std(values)
        results.append({
            'method': method,
            'metric': metric,
            'setting': '',
            'value': mean_val,
            'std_dev': std_val,
            'n_runs': len(values),
        })

    return results
