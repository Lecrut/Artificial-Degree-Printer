"""Orchestrates the full anomaly-detection experiment: generates datasets, runs all detectors (zscore, static RSS at three subspace fractions, adaptive RSS), computes metrics from continuous anomaly scores with method-specific thresholds, aggregates across repetitions, and writes results.csv."""
import numpy as np
import pandas as pd
import parameters
from data_generator import generate_dataset
from detector import detect_zscore, detect_rss, detect_adaptive_rss
from evaluation import compute_metrics
METHOD_ZSCORE: str = 'zscore'
METHOD_RSS_LOW: str = 'rss_low'
METHOD_RSS_MID: str = 'rss_mid'
METHOD_RSS_HIGH: str = 'rss_high'
METHOD_ADAPTIVE_RSS: str = 'adaptive_rss'
METRIC_F1: str = 'f1_score'
METRIC_AUC: str = 'auc_roc'
METRIC_PAF1: str = 'point_adjusted_f1'
SETTING_SUBSPACE_FRACTION: str = 'subspace_fraction'
METHOD_THRESHOLDS: dict[str, float] = {METHOD_ZSCORE: parameters.Z_SCORE_THRESHOLD_STATIC, METHOD_RSS_LOW: parameters.Z_SCORE_THRESHOLD_STATIC, METHOD_RSS_MID: parameters.Z_SCORE_THRESHOLD_STATIC, METHOD_RSS_HIGH: parameters.Z_SCORE_THRESHOLD_STATIC, METHOD_ADAPTIVE_RSS: parameters.Z_SCORE_THRESHOLD_ADAPTIVE}

def run_experiment() -> None:
    """Runs the full anomaly-detection experiment and writes results.csv and results_raw.csv.

    Produces tidy CSV files with columns: method, metric, value, std_dev, n_runs, setting.
    """
    from collections import defaultdict
    raw_rows: list[dict[str, object]] = []
    results: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    metric_names = [METRIC_F1, METRIC_AUC, METRIC_PAF1]
    all_methods = [METHOD_ZSCORE, METHOD_RSS_LOW, METHOD_RSS_MID, METHOD_RSS_HIGH, METHOD_ADAPTIVE_RSS]
    subspace_fractions = [(METHOD_RSS_LOW, parameters.SUBSPACE_FRACTION_LOW), (METHOD_RSS_MID, parameters.SUBSPACE_FRACTION_MID), (METHOD_RSS_HIGH, parameters.SUBSPACE_FRACTION_HIGH)]
    for dataset_idx in range(parameters.N_DATASETS):
        for rep_idx, rep_seed in enumerate(parameters.RANDOM_SEEDS):
            seed = dataset_idx * len(parameters.RANDOM_SEEDS) + rep_idx
            signals, ground_truth = generate_dataset(seed)
            for sig_idx in range(parameters.N_SIGNALS_PER_DATASET):
                single_signal = signals[sig_idx]
                single_gt = ground_truth[sig_idx]
                scores, _ = detect_zscore(single_signal, METHOD_THRESHOLDS[METHOD_ZSCORE])
                metrics = compute_metrics(scores, single_gt)
                for metric_name in metric_names:
                    raw_rows.append({'method': METHOD_ZSCORE, 'metric': metric_name, 'value': float(metrics[metric_name]), 'std_dev': '', 'n_runs': '', 'setting': ''})
                    results[METHOD_ZSCORE, metric_name, ''].append(float(metrics[metric_name]))
                scores, _ = detect_adaptive_rss(single_signal, parameters.N_SUBSPACES_ADAPTIVE, METHOD_THRESHOLDS[METHOD_ADAPTIVE_RSS], seed)
                metrics = compute_metrics(scores, single_gt)
                for metric_name in metric_names:
                    raw_rows.append({'method': METHOD_ADAPTIVE_RSS, 'metric': metric_name, 'value': float(metrics[metric_name]), 'std_dev': '', 'n_runs': '', 'setting': ''})
                    results[METHOD_ADAPTIVE_RSS, metric_name, ''].append(float(metrics[metric_name]))
                for method_name, fraction in subspace_fractions:
                    setting = f'{SETTING_SUBSPACE_FRACTION}={fraction}'
                    scores, _ = detect_rss(single_signal, parameters.N_SUBSPACES_STATIC, fraction, METHOD_THRESHOLDS[method_name], seed)
                    metrics = compute_metrics(scores, single_gt)
                    for metric_name in metric_names:
                        raw_rows.append({'method': method_name, 'metric': metric_name, 'value': float(metrics[metric_name]), 'std_dev': '', 'n_runs': '', 'setting': setting})
                        results[method_name, metric_name, setting].append(float(metrics[metric_name]))
    raw_df = pd.DataFrame(raw_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    raw_df.to_csv('results_raw.csv', index=False)
    agg_rows: list[dict[str, object]] = []
    per_setting_values: dict[tuple[str, str, str], list[float]] = defaultdict(list)
    for key in results:
        method, metric_name, setting_str = key
        for val in results[key]:
            per_setting_values[method, metric_name, setting_str].append(val)
    settings_by_method_metric: dict[tuple[str, str], set[str]] = defaultdict(set)
    for key in per_setting_values:
        method, metric_name, setting_str = key
        if setting_str:
            settings_by_method_metric[method, metric_name].add(setting_str)
    for method in all_methods:
        for metric_name in metric_names:
            for setting_str in sorted(settings_by_method_metric[method, metric_name]):
                vals = per_setting_values[method, metric_name, setting_str]
                agg_rows.append({'method': method, 'metric': metric_name, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0, 'n_runs': len(vals), 'setting': setting_str})
            all_vals = list(per_setting_values[method, metric_name, ''])
            for setting_str in sorted(settings_by_method_metric[method, metric_name]):
                all_vals.extend(per_setting_values[method, metric_name, setting_str])
            agg_rows.append({'method': method, 'metric': metric_name, 'value': float(np.mean(all_vals)) if all_vals else 0.0, 'std_dev': float(np.std(all_vals, ddof=1)) if len(all_vals) > 1 else 0.0, 'n_runs': len(all_vals), 'setting': ''})
    agg_df = pd.DataFrame(agg_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    agg_df.to_csv('results.csv', index=False)
