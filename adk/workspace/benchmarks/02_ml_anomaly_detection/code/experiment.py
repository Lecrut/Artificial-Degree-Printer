"""Orchestrates the full reproducible experiment: generates multi-channel physiological telemetry data, runs both the baseline Z-score and proposed random-subspace ensemble detectors across all factor-level conditions and repetitions, aggregates metrics and writes tidy results to results.csv."""
import math

import numpy as np
from pandas import DataFrame
import parameters
from data_generator import generate_normal_signal, inject_anomalies
from baseline_detector import ZScoreDetector
from random_subspace_detector import RandomSubspaceDetector
from evaluator import compute_metrics

AGGREGATE_SETTING_KEY: str = ''
_METRICS: list[str] = ['precision_at_recall_90', 'f1_score', 'detection_rate']


def run_experiment() -> None:
    """Runs the full reproducible anomaly-detection experiment and writes results.csv to the current working directory."""
    for _key, _val in parameters.SMOKE_OVERRIDES.items():
        if hasattr(parameters, _key):
            setattr(parameters, _key, _val)

    n_channels: int = parameters.N_CHANNELS
    n_samples: int = parameters.N_SAMPLES
    anomaly_types: list[str] = parameters.ANOMALY_TYPES
    random_seeds: list[int] = parameters.RANDOM_SEEDS
    n_estimators: int = parameters.N_ESTIMATORS
    rolling_window: int = parameters.ROLLING_WINDOW
    detection_tolerance: int = parameters.DETECTION_TOLERANCE
    z_score_threshold: float = parameters.Z_SCORE_THRESHOLD
    subspace_fraction_levels: list[float] = parameters.SUBSPACE_FRACTION_LEVELS
    n_anomalies_levels: list[int] = parameters.N_ANOMALIES_LEVELS

    # per_seed_rows: one row per individual trial (one seed, one condition)
    per_seed_rows: list[dict[str, object]] = []
    # per_condition_rows: one row per (method, metric, n_anomalies[, fraction]) aggregated over seeds
    per_condition_rows: list[dict[str, object]] = []

    for current_n_anomalies in n_anomalies_levels:
        # --- Z-score baseline: collect per-seed metrics ---
        zscore_per_seed: dict[str, list[float]] = {m: [] for m in _METRICS}
        # --- Random subspace: separate accumulator per fraction level ---
        subspace_per_seed: dict[float, dict[str, list[float]]] = {
            frac: {m: [] for m in _METRICS}
            for frac in subspace_fraction_levels
        }

        for rep_seed in random_seeds:
            normal_signal, _ = generate_normal_signal(
                n_channels=n_channels, n_samples=n_samples, seed=rep_seed
            )
            test_signal, labels = inject_anomalies(
                signal=normal_signal,
                anomaly_types=anomaly_types,
                n_anomalies=current_n_anomalies,
                seed=rep_seed,
            )

            # --- Z-score detector ---
            zscore_detector = ZScoreDetector(
                threshold=z_score_threshold, rolling_window=rolling_window
            )
            zscore_detector.fit(normal_signal)
            zscore_pred = np.array(zscore_detector.predict(test_signal))
            zscore_metrics = compute_metrics(
                y_true=labels, y_pred=zscore_pred, tolerance=detection_tolerance
            )
            for metric_name in _METRICS:
                metric_val = float(zscore_metrics[metric_name])
                zscore_per_seed[metric_name].append(metric_val)
                per_seed_rows.append({
                    'method': 'z_score_detector',
                    'metric': metric_name,
                    'value': metric_val,
                    'std_dev': float('nan'),
                    'n_runs': 1,
                    'setting': f'n_anomalies={current_n_anomalies}',
                })

            # --- Random subspace ensemble detector ---
            for current_subspace_fraction in subspace_fraction_levels:
                np.random.seed(rep_seed)
                subspace_detector = RandomSubspaceDetector(
                    n_estimators=n_estimators,
                    subspace_fraction=current_subspace_fraction,
                    threshold=z_score_threshold,
                    rolling_window=rolling_window,
                )
                subspace_detector.fit(normal_signal)
                subspace_pred = np.array(
                    subspace_detector.predict(test_signal)
                )
                subspace_metrics = compute_metrics(
                    y_true=labels, y_pred=subspace_pred,
                    tolerance=detection_tolerance,
                )
                for metric_name in _METRICS:
                    metric_val = float(subspace_metrics[metric_name])
                    subspace_per_seed[current_subspace_fraction][metric_name].append(metric_val)
                    per_seed_rows.append({
                        'method': 'random_subspace_ensemble',
                        'metric': metric_name,
                        'value': metric_val,
                        'std_dev': float('nan'),
                        'n_runs': 1,
                        'setting': (
                            f'subspace_fraction={current_subspace_fraction}'
                            f';n_anomalies={current_n_anomalies}'
                        ),
                    })

        # --- Per-condition rows for Z-score (aggregated over seeds) ---
        zscore_setting = f'n_anomalies={current_n_anomalies}'
        for metric_name in _METRICS:
            vals = zscore_per_seed[metric_name]
            n_seeds = len(vals)
            per_condition_rows.append({
                'method': 'z_score_detector',
                'metric': metric_name,
                'value': float(np.mean(vals)),
                'std_dev': float(np.std(vals, ddof=1)) if n_seeds > 1 else 0.0,
                'n_runs': n_seeds,
                'setting': zscore_setting,
            })

        # --- Per-condition rows for each subspace fraction level ---
        for current_subspace_fraction in subspace_fraction_levels:
            subspace_setting = (
                f'subspace_fraction={current_subspace_fraction}'
                f';n_anomalies={current_n_anomalies}'
            )
            frac_metrics = subspace_per_seed[current_subspace_fraction]
            for metric_name in _METRICS:
                vals = frac_metrics[metric_name]
                n_seeds = len(vals)
                per_condition_rows.append({
                    'method': 'random_subspace_ensemble',
                    'metric': metric_name,
                    'value': float(np.mean(vals)),
                    'std_dev': float(np.std(vals, ddof=1)) if n_seeds > 1 else 0.0,
                    'n_runs': n_seeds,
                    'setting': subspace_setting,
                })

    # --- Aggregate rows (setting='') computed from per-condition rows ---
    per_condition_df = DataFrame(per_condition_rows)
    aggregate_rows: list[dict[str, object]] = []
    for method in ['z_score_detector', 'random_subspace_ensemble']:
        for metric_name in _METRICS:
            mask = (
                (per_condition_df['method'] == method)
                & (per_condition_df['metric'] == metric_name)
            )
            values = per_condition_df.loc[mask, 'value'].astype(float).tolist()
            n_conditions = len(values)
            aggregate_rows.append({
                'method': method,
                'metric': metric_name,
                'value': float(np.mean(values)),
                'std_dev': float(np.std(values, ddof=1)) if n_conditions > 1 else 0.0,
                'n_runs': n_conditions,
                'setting': AGGREGATE_SETTING_KEY,
            })

    # --- Write all three tiers to results.csv ---
    import pandas as pd
    df_agg = DataFrame(aggregate_rows)
    result_df = pd.concat(
        [DataFrame(per_seed_rows), per_condition_df, df_agg],
        ignore_index=True,
    )
    result_df.to_csv('results.csv', index=False)
