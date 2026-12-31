"""Orchestrate the full anomaly-detection experiment: generate data for every condition and repetition, fit and score both detectors, compute AUROC, AUPRC and F1 from continuous scores and binary labels respectively, and write tidy results.csv."""
import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, average_precision_score, f1_score
from parameters import N_CHANNELS, N_SAMPLES, N_SUBSPACES, N_TREES, SUBSAMPLE_SIZE, DEVIATION_WEIGHT, Z_THRESHOLD, ANOMALY_FRACTION, N_REPEATS, SEEDS, ANOMALY_SUBSET_LEVELS, SMOKE_OVERRIDES
from data_generator import generate_dataset
from zscore_detector import ZScoreDetector
from random_subspace_detector import RandomSubspaceDetector
TRAIN_FRACTION: float = 0.8
SMOKE_MODE: bool = False

def _apply_smoke_overrides() -> None:
    """Apply smoke-test overrides from SMOKE_OVERRIDES to module-level constants."""
    global N_SAMPLES, N_SUBSPACES, N_TREES, SUBSAMPLE_SIZE, N_REPEATS
    if 'N_SAMPLES' in SMOKE_OVERRIDES:
        N_SAMPLES = SMOKE_OVERRIDES['N_SAMPLES']
    if 'N_SUBSPACES' in SMOKE_OVERRIDES:
        N_SUBSPACES = SMOKE_OVERRIDES['N_SUBSPACES']
    if 'N_TREES' in SMOKE_OVERRIDES:
        N_TREES = SMOKE_OVERRIDES['N_TREES']
    if 'SUBSAMPLE_SIZE' in SMOKE_OVERRIDES:
        SUBSAMPLE_SIZE = SMOKE_OVERRIDES['SUBSAMPLE_SIZE']
    if 'N_REPEATS' in SMOKE_OVERRIDES:
        N_REPEATS = SMOKE_OVERRIDES['N_REPEATS']

def _aggregate_values(values: list[float], stds: list[float] | None=None) -> tuple[float, float, int]:
    """Aggregate a list of metric values into mean, std and count."""
    arr = np.array(values, dtype=float)
    n = len(arr)
    if n == 0:
        return (float('nan'), 0.0, 0)
    if np.all(np.isnan(arr)):
        return (float('nan'), 0.0, n)
    mean_val = float(np.nanmean(arr))
    if n <= 1:
        std_val = 0.0
    elif stds is not None:
        std_val = float(np.sqrt(np.nanmean(np.array(stds, dtype=float) ** 2)))
    else:
        std_val = float(np.nanstd(arr, ddof=1))
    return (mean_val, std_val, n)

def run_experiment() -> None:
    """Run the full anomaly-detection experiment and write results.csv."""
    _apply_smoke_overrides()
    methods: list[str] = ['random_subspace', 'zscore']
    metric_names: list[str] = ['AUROC', 'AUPRC', 'F1']
    condition_results: dict[str, dict[str, dict[str, tuple[float, float, int]]]] = {method: {metric: {} for metric in metric_names} for method in methods}
    raw_results: dict[str, dict[str, dict[str, list[float]]]] = {method: {metric: {} for metric in metric_names} for method in methods}
    for level in ANOMALY_SUBSET_LEVELS:
        per_seed_metrics: dict[str, dict[str, list[float]]] = {method: {metric: [] for metric in metric_names} for method in methods}
        for seed in SEEDS[:N_REPEATS]:
            X, y = generate_dataset(n_samples=N_SAMPLES, n_channels=N_CHANNELS, anomaly_fraction=ANOMALY_FRACTION, anomaly_subset_size=level, seed=seed)
            split_idx: int = int(len(X) * TRAIN_FRACTION)
            X_train, X_test = (X[:split_idx], X[split_idx:])
            y_test = y[split_idx:]
            zscore_det = ZScoreDetector(threshold=Z_THRESHOLD)
            zscore_det.fit(X_train)
            zscore_labels: np.ndarray = np.array([lbl for _, lbl in zscore_det.score(X_test)])
            zscore_continuous: np.ndarray = zscore_det.score_continuous(X_test)
            rs_det = RandomSubspaceDetector(n_subspaces=N_SUBSPACES, n_trees=N_TREES, subsample_size=SUBSAMPLE_SIZE, deviation_weight=DEVIATION_WEIGHT)
            rs_det.fit(X_train)
            rs_labels: np.ndarray = np.array([lbl for _, lbl in rs_det.score(X_test)])
            rs_continuous: np.ndarray = rs_det.score_continuous(X_test)
            det_label_map: dict[str, np.ndarray] = {'zscore': zscore_labels, 'random_subspace': rs_labels}
            det_continuous_map: dict[str, np.ndarray] = {'zscore': zscore_continuous, 'random_subspace': rs_continuous}
            for method in methods:
                det_labels = det_label_map[method]
                det_scores = det_continuous_map[method]
                unique_scores = np.unique(det_scores)
                if len(unique_scores) >= 2:
                    auroc_val: float = float(roc_auc_score(y_test, det_scores))
                    auprc_val: float = float(average_precision_score(y_test, det_scores))
                else:
                    auroc_val = float('nan')
                    auprc_val = float('nan')
                f1_val: float = float(f1_score(y_test, det_labels, zero_division=0))
                per_seed_metrics[method]['AUROC'].append(auroc_val)
                per_seed_metrics[method]['AUPRC'].append(auprc_val)
                per_seed_metrics[method]['F1'].append(f1_val)
        setting_key: str = f'anomaly_subset={level}'
        for method in methods:
            for metric in metric_names:
                mean_val, std_val, n_seeds = _aggregate_values(per_seed_metrics[method][metric])
                condition_results[method][metric][setting_key] = (mean_val, std_val, n_seeds)
                raw_results[method][metric][setting_key] = per_seed_metrics[method][metric]
    rows: list[dict[str, object]] = []
    for method in methods:
        for metric in metric_names:
            total_n: int = 0
            for setting_key, (mv, sv, nv) in condition_results[method][metric].items():
                total_n += nv
                rows.append({'method': method, 'metric': metric, 'value': mv, 'std_dev': sv, 'n_runs': nv, 'setting': setting_key})
            all_raw_values: list[float] = []
            for setting_key in condition_results[method][metric]:
                all_raw_values.extend(raw_results[method][metric][setting_key])
            grand_mean, grand_std, _ = _aggregate_values(all_raw_values)
            rows.append({'method': method, 'metric': metric, 'value': grand_mean, 'std_dev': grand_std, 'n_runs': total_n, 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv('results.csv', index=False)
