"""Orchestrate the comparison between detectors: run all detectors on generated data across seeds and repetitions, compute per-run metrics, and aggregate results with confidence intervals."""
from parameters import N_REPETITIONS, N_SEEDS_PER_REPETITION, CONTAMINATION_RATIOS, RANDOM_SEED_BASE, CONFIDENCE_LEVEL, Z_THRESHOLD, N_TEST_SAMPLES
from data_generator import generate_with_anomalies
from zscore_baseline import ZScoreDetector
from random_subspace_detector import RandomSubspaceDetector
from sklearn.metrics import f1_score, precision_score, recall_score
import numpy as np
import scipy.stats
_DEFAULT_N_REPETITIONS: int = N_REPETITIONS
_DEFAULT_N_SEEDS: int = N_SEEDS_PER_REPETITION
_DEFAULT_SEED_BASE: int = RANDOM_SEED_BASE
_DEFAULT_CONFIDENCE_LEVEL: float = CONFIDENCE_LEVEL
_AGGREGATE_METRICS: list = ['f1_score', 'precision', 'recall']

def evaluate_all(n_repetitions: int | None=None, n_seeds: int | None=None) -> list[dict]:
    """Run the full comparison pipeline across detectors, contamination ratios, repetitions and seeds, returning raw per-run metric records."""
    from parameters import N_SUBSPACES, SUBSPACE_FRACTION
    if n_repetitions is None:
        n_repetitions = _DEFAULT_N_REPETITIONS
    if n_seeds is None:
        n_seeds = _DEFAULT_N_SEEDS
    raw_results: list[dict] = []
    run_id_counter: int = 1
    for contamination_ratio in CONTAMINATION_RATIOS:
        for repetition in range(n_repetitions):
            for seed_index in range(n_seeds):
                global_seed = _DEFAULT_SEED_BASE + repetition * n_seeds + seed_index
                data, y_true = generate_with_anomalies(seed=global_seed, contamination_ratio=contamination_ratio)
                for method_name in ('zscore', 'random_subspace'):
                    if method_name == 'zscore':
                        detector = ZScoreDetector(threshold=Z_THRESHOLD)
                    else:
                        detector = RandomSubspaceDetector(n_subspaces=N_SUBSPACES, subspace_fraction=SUBSPACE_FRACTION, aggregation='majority')
                    y_pred = detector.detect(data, threshold=Z_THRESHOLD)
                    metrics = compute_metrics([int(v) for v in y_true], [int(v) for v in y_pred])
                    record: dict[str, object] = {'run_id': run_id_counter, 'method': method_name, 'contamination_ratio': contamination_ratio, 'repetition': repetition, 'seed_index': seed_index, 'f1_score': metrics['f1_score'], 'precision': metrics['precision'], 'recall': metrics['recall'], 'y_true': y_true, 'y_pred': y_pred}
                    raw_results.append(record)
                    run_id_counter += 1
    return raw_results

def compute_metrics(y_true: list[int], y_pred: list[int]) -> dict[str, float | int]:
    """Compute anomaly-detection metrics from ground-truth and predicted binary labels."""
    y_true_arr = np.asarray(y_true, dtype=int)
    y_pred_arr = np.asarray(y_pred, dtype=int)
    if len(y_true_arr) != len(y_pred_arr):
        raise ValueError('y_true and y_pred must have the same length')
    if len(y_true_arr) == 0:
        return {'f1_score': 0.0, 'precision': 0.0, 'recall': 0.0, 'n_true_anomalies': 0}
    return {'f1_score': float(f1_score(y_true_arr, y_pred_arr, zero_division=0)), 'precision': float(precision_score(y_true_arr, y_pred_arr, zero_division=0)), 'recall': float(recall_score(y_true_arr, y_pred_arr, zero_division=0)), 'n_true_anomalies': int(np.sum(y_true_arr == 1))}

def aggregate_results(raw_results: list[dict], metrics: list[str] | None=None) -> list[dict]:
    """Aggregate raw per-run results by (method, metric, setting)."""
    if metrics is None:
        metrics = _AGGREGATE_METRICS
    if not raw_results:
        return []
    groups: dict[tuple[str, str, str], list[float]] = {}
    for record in raw_results:
        method = record['method']
        contamination_ratio = record['contamination_ratio']
        setting = f'contamination_ratio={contamination_ratio}'
        for metric in metrics:
            key = (method, metric, setting)
            if key not in groups:
                groups[key] = []
            groups[key].append(float(record[metric]))
    aggregated: list[dict] = []
    for (method, metric, setting), values in groups.items():
        n_runs = len(values)
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1)) if n_runs > 1 else 0.0
        if n_runs == 1:
            ci_low = mean
            ci_high = mean
        else:
            se = std / np.sqrt(n_runs)
            ci_low, ci_high = scipy.stats.t.interval(_DEFAULT_CONFIDENCE_LEVEL, n_runs - 1, loc=mean, scale=se)
            ci_low = float(ci_low)
            ci_high = float(ci_high)
        aggregated.append({'method': method, 'metric': metric, 'setting': setting, 'mean': mean, 'std': std, 'n_runs': n_runs, 'ci_low': ci_low, 'ci_high': ci_high})
    aggregated.sort(key=lambda r: (r['metric'], r['method'], r['setting']))
    return aggregated

def aggregate_overall(raw_results: list[dict], metrics: list[str] | None=None) -> list[dict]:
    """Pool all raw per-run results per (method, metric) across all settings."""
    if metrics is None:
        metrics = _AGGREGATE_METRICS
    if not raw_results:
        return []
    groups: dict[tuple[str, str], list[float]] = {}
    for record in raw_results:
        method = record['method']
        for metric in metrics:
            key = (method, metric)
            if key not in groups:
                groups[key] = []
            groups[key].append(float(record[metric]))
    aggregated: list[dict] = []
    for (method, metric), values in groups.items():
        n_runs = len(values)
        mean = float(np.mean(values))
        std = float(np.std(values, ddof=1)) if n_runs > 1 else 0.0
        if n_runs == 1:
            ci_low = mean
            ci_high = mean
        else:
            se = std / np.sqrt(n_runs)
            ci_low, ci_high = scipy.stats.t.interval(_DEFAULT_CONFIDENCE_LEVEL, n_runs - 1, loc=mean, scale=se)
            ci_low = float(ci_low)
            ci_high = float(ci_high)
        aggregated.append({'method': method, 'metric': metric, 'setting': '', 'mean': mean, 'std': std, 'n_runs': n_runs, 'ci_low': ci_low, 'ci_high': ci_high})
    aggregated.sort(key=lambda r: (r['metric'], r['method']))
    return aggregated
