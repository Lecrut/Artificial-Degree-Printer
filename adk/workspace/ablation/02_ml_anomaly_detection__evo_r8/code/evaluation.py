"""Mierzenie jakości detekcji anomalii: obliczanie precyzji, czułości, F1-score i odchylenia standardowego F1 na podstawie predykcji binarnych i wektora ground truth."""
from typing import Any
import numpy as np
F1_SCORE: str = 'f1_score'
F1_STD: str = 'f1_std'
PRECISION: str = 'precision'
RECALL: str = 'recall'
METHOD: str = 'method'
SETTING: str = 'setting'
N_RUNS: str = 'n_runs'
STD_DEV: str = 'std_dev'
VALUE: str = 'value'

def compute_metrics(scores: list[float] | np.ndarray, ground_truth: list[int] | np.ndarray, threshold: float) -> dict[str, float]:
    """Compute point-wise anomaly detection quality metrics by comparing continuous detector scores against a binary ground-truth array at the given threshold. Both scores and ground_truth are array-like (either a Python list or a numpy ndarray) of the same length, one entry per time point. Scores above or equal to the threshold are predicted as anomalies (1); scores below are predicted as normal (0). Returns a dict with exactly four keys: 'precision' (float in [0, 1], the fraction of predicted anomalies that are true anomalies; 0.0 when no points are predicted positive), 'recall' (float in [0, 1], the fraction of true anomalies that are correctly detected; 0.0 when ground_truth contains no positive samples), 'f1_score' (float in [0, 1], the harmonic mean of precision and recall; 0.0 when both precision and recall are zero). The dict does not contain 'f1_std'; that value is populated by aggregate_metrics across repetitions. Both inputs must have the same length; an empty input raises ValueError."""
    scores_arr = np.asarray(scores, dtype=np.float64)
    gt_arr = np.asarray(ground_truth, dtype=np.int32)
    if scores_arr.shape[0] == 0 or gt_arr.shape[0] == 0:
        raise ValueError('Inputs must be non-empty.')
    if scores_arr.shape[0] != gt_arr.shape[0]:
        raise ValueError('scores and ground_truth must have the same length.')
    predicted = (scores_arr >= threshold).astype(np.int32)
    true_pos = int(np.sum((predicted == 1) & (gt_arr == 1)))
    false_pos = int(np.sum((predicted == 1) & (gt_arr == 0)))
    false_neg = int(np.sum((predicted == 0) & (gt_arr == 1)))
    precision = float(true_pos / (true_pos + false_pos)) if true_pos + false_pos > 0 else 0.0
    recall = float(true_pos / (true_pos + false_neg)) if true_pos + false_neg > 0 else 0.0
    f1 = float(2.0 * precision * recall / (precision + recall)) if precision + recall > 0 else 0.0
    return {PRECISION: precision, RECALL: recall, F1_SCORE: f1}

def aggregate_metrics(all_runs: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Aggregate per-repetition metric dicts (as returned by compute_metrics) together with method labels and experimental settings into tidy result rows suitable for writing to results.csv. Each element of all_runs is a dict with keys: 'method' (str, detector name such as 'random_subspace' or 'dif'), 'setting' (str, semicolon-joined key=value pairs describing the experimental condition, e.g. 'n_subspaces=20;subspace_fraction=0.5', or empty string for the aggregate row), and one key per metric name used in the experiment (e.g. 'precision', 'recall', 'f1_score'). For each unique (method, setting) group the function: (1) produces one aggregate row per metric with keys 'method', 'metric' (the metric name string), 'value' (float, the mean across repetitions), 'std_dev' (float, the sample standard deviation with ddof=1 across repetitions; 0.0 when the group has only one repetition), 'n_runs' (int, the number of repetitions), and 'setting' (the group's setting string); (2) additionally produces one aggregate row per metric for the overall summary with setting set to the empty string, pooling all runs of that method across every setting. Within a group, rows with missing metric keys are skipped for that metric. Returns a list of dicts with keys 'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'. An empty all_runs returns an empty list."""
    if not all_runs:
        return []
    from collections import defaultdict
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    all_metric_names: set[str] = set()
    for run in all_runs:
        method = run[METHOD]
        setting = run[SETTING]
        groups[method, setting].append(run)
        for key, val in run.items():
            if key not in (METHOD, SETTING):
                all_metric_names.add(key)
    results: list[dict[str, Any]] = []
    method_runs: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for (method, setting), runs in groups.items():
        method_runs[method].extend(runs)
        for metric_name in sorted(all_metric_names):
            values = [r[metric_name] for r in runs if metric_name in r]
            if not values:
                continue
            n = len(values)
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if n > 1 else 0.0
            results.append({METHOD: method, 'metric': metric_name, VALUE: mean_val, STD_DEV: std_val, N_RUNS: n, SETTING: setting})
    for method, runs in method_runs.items():
        for metric_name in sorted(all_metric_names):
            values = [r[metric_name] for r in runs if metric_name in r]
            if not values:
                continue
            n = len(values)
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if n > 1 else 0.0
            results.append({METHOD: method, 'metric': metric_name, VALUE: mean_val, STD_DEV: std_val, N_RUNS: n, SETTING: ''})
    return results
