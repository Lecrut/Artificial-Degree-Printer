"""Orchestrates the full anomaly-detection experiment: iterates over the full Cartesian product of all factor levels (anomaly_ratio x anomaly_type), repetitions, and detector methods, evaluates each detector on synthetic telemetry data, and writes aggregated results to results.csv."""
import os
from itertools import product
from typing import Any

import numpy as np
import pandas as pd

from craftiif_baseline import CRAFTIIFBaseline
from data_generator import generate_dataset
from evaluator import compute_metrics
from parameters import (
    ANOMALY_RATIO_LEVELS,
    ANOMALY_TYPE_LEVELS,
    CRAFTIIF_CONTAMINATION,
    IF_CONTAMINATION,
    IF_ESTIMATORS,
    N_CHANNELS,
    N_NORMAL_SAMPLES,
    N_REPETITIONS,
    N_SUBSPACES,
    N_TIME_STEPS,
    RANDOM_SEEDS,
    SMOKE_OVERRIDES,
    SUBSPACE_FRACTION,
    ZSCORE_THRESHOLD,
    ZSCORE_WINDOW,
)
from random_subspace_if import RandomSubspaceIF
from zscore_baseline import ZScoreBaseline

RESULTS_FILE: str = 'results.csv'
_METRICS: list[str] = ['f1', 'auc_pr', 'precision', 'recall']
_METHOD_NAMES: list[str] = ['random_subspace_if', 'zscore_baseline', 'craftiif_baseline']


def _aggregate(
    values: list[float],
) -> tuple[float, float, int]:
    """Computes median, IQR, and count from a list of values."""
    arr = np.array(values)
    median = float(np.median(arr))
    if len(arr) > 1:
        q1 = float(np.percentile(arr, 25))
        q3 = float(np.percentile(arr, 75))
        iqr = q3 - q1
    else:
        iqr = 0.0
    return median, iqr, len(arr)


def run_experiment() -> None:
    """Runs the full experiment and writes results to 'results.csv' in the current working directory.

    Checks the SMOKE_TEST environment variable; if set to '1', applies SMOKE_OVERRIDES
    to the parameters module and re-reads all experiment constants. Iterates over the
    Cartesian product of anomaly_ratio x anomaly_type, and for each condition over every
    seed x repetition, generating data, fitting detectors on normal-only samples, scoring,
    and collecting raw trial results. Then aggregates by each unique (ratio, type)
    combination plus per-factor marginal rows and a grand-aggregate row.
    """
    if os.environ.get('SMOKE_TEST', '0') == '1':
        import parameters as _params
        for _key, _val in SMOKE_OVERRIDES.items():
            setattr(_params, _key, _val)
        n_channels = _params.N_CHANNELS
        n_time_steps = _params.N_TIME_STEPS
        n_normal_samples = _params.N_NORMAL_SAMPLES
        anomaly_ratio_levels = _params.ANOMALY_RATIO_LEVELS
        anomaly_type_levels = _params.ANOMALY_TYPE_LEVELS
        random_seeds = _params.RANDOM_SEEDS
        n_repetitions = _params.N_REPETITIONS
        n_subspaces = _params.N_SUBSPACES
        subspace_fraction = _params.SUBSPACE_FRACTION
        if_estimators = _params.IF_ESTIMATORS
        if_contamination = _params.IF_CONTAMINATION
        craftiif_contamination = _params.CRAFTIIF_CONTAMINATION
        zscore_threshold = _params.ZSCORE_THRESHOLD
        zscore_window = _params.ZSCORE_WINDOW
    else:
        n_channels = N_CHANNELS
        n_time_steps = N_TIME_STEPS
        n_normal_samples = N_NORMAL_SAMPLES
        anomaly_ratio_levels = ANOMALY_RATIO_LEVELS
        anomaly_type_levels = ANOMALY_TYPE_LEVELS
        random_seeds = RANDOM_SEEDS
        n_repetitions = N_REPETITIONS
        n_subspaces = N_SUBSPACES
        subspace_fraction = SUBSPACE_FRACTION
        if_estimators = IF_ESTIMATORS
        if_contamination = IF_CONTAMINATION
        craftiif_contamination = CRAFTIIF_CONTAMINATION
        zscore_threshold = ZSCORE_THRESHOLD
        zscore_window = ZSCORE_WINDOW

    # Collect raw trial results: each entry is one trial with its factor values and metrics
    # key: (method_name, metric_name), value: list of (ratio, atype, value)
    trial_data: dict[tuple[str, str], list[tuple[float, str, float]]] = {
        (m, met): [] for m in _METHOD_NAMES for met in _METRICS
    }

    for ratio, atype in product(anomaly_ratio_levels, anomaly_type_levels):
        for seed in random_seeds:
            for rep in range(n_repetitions):
                trial_seed = seed * (n_repetitions + 1) + rep
                rng = np.random.default_rng(trial_seed)
                data, labels, _ = generate_dataset(
                    n_channels, n_time_steps, n_normal_samples, ratio, atype, rng
                )
                data = np.asarray(data, dtype=np.float64)
                labels = np.asarray(labels, dtype=np.int8)
                normal_mask = labels == 0
                train_features = data[normal_mask]
                test_features = data

                rsif = RandomSubspaceIF(
                    n_subspaces, subspace_fraction, if_estimators,
                    if_contamination, trial_seed
                )
                rsif.fit(train_features)
                rsif_scores = -np.array(rsif.score(test_features))
                m_rsif = compute_metrics(labels, rsif_scores)

                zs = ZScoreBaseline(zscore_threshold, zscore_window)
                zs.fit(train_features)
                zs_scores = np.array(zs.score(test_features))
                m_zs = compute_metrics(labels, zs_scores)

                ciif = CRAFTIIFBaseline(
                    n_subspaces, if_estimators, craftiif_contamination, trial_seed
                )
                ciif.fit(train_features)
                ciif_scores = np.array(ciif.score(test_features))
                m_ciif = compute_metrics(labels, ciif_scores)

                method_metrics = [
                    ('random_subspace_if', m_rsif),
                    ('zscore_baseline', m_zs),
                    ('craftiif_baseline', m_ciif),
                ]
                for method_name, metrics in method_metrics:
                    for metric_name in _METRICS:
                        trial_data[(method_name, metric_name)].append(
                            (ratio, atype, float(metrics[metric_name]))
                        )

    # Build results.csv rows from collected trial data
    all_rows: list[dict[str, Any]] = []

    # Build unique (ratio, atype) combinations from the trial entries
    unique_combos: set[tuple[float, str]] = set()
    for method_name in _METHOD_NAMES:
        for metric_name in _METRICS:
            for r, a, _ in trial_data[(method_name, metric_name)]:
                unique_combos.add((r, a))

    # Sort combos deterministically (by ratio then type)
    sorted_combos = sorted(unique_combos, key=lambda x: (x[0], x[1]))

    # Per-factor marginal levels
    unique_ratios: list[float] = sorted(set(r for r, _ in unique_combos))
    unique_atypes: list[str] = sorted(set(a for _, a in unique_combos))

    for method_name in _METHOD_NAMES:
        for metric_name in _METRICS:
            entries = trial_data[(method_name, metric_name)]

            # Per-combination rows: one row per (ratio, atype) pair
            for ratio, atype in sorted_combos:
                vals = [
                    v for r, a, v in entries if r == ratio and a == atype
                ]
                if vals:
                    value, iqr, n_runs = _aggregate(vals)
                    setting = f'anomaly_ratio={ratio};anomaly_type={atype}'
                    all_rows.append({
                        'method': method_name,
                        'metric': metric_name,
                        'value': value,
                        'std_dev': iqr,
                        'n_runs': n_runs,
                        'setting': setting,
                    })

            # Per-factor rows for anomaly_ratio (marginal over all types)
            for ratio in unique_ratios:
                vals = [v for r, _, v in entries if r == ratio]
                if vals:
                    value, iqr, n_runs = _aggregate(vals)
                    setting = f'anomaly_ratio={ratio}'
                    all_rows.append({
                        'method': method_name,
                        'metric': metric_name,
                        'value': value,
                        'std_dev': iqr,
                        'n_runs': n_runs,
                        'setting': setting,
                    })

            # Per-factor rows for anomaly_type (marginal over all ratios)
            for atype in unique_atypes:
                vals = [v for _, a, v in entries if a == atype]
                if vals:
                    value, iqr, n_runs = _aggregate(vals)
                    setting = f'anomaly_type={atype}'
                    all_rows.append({
                        'method': method_name,
                        'metric': metric_name,
                        'value': value,
                        'std_dev': iqr,
                        'n_runs': n_runs,
                        'setting': setting,
                    })

            # Grand aggregate (empty setting) pooling all trials
            all_vals = [v for _, _, v in entries]
            if all_vals:
                value, iqr, n_runs = _aggregate(all_vals)
                all_rows.append({
                    'method': method_name,
                    'metric': metric_name,
                    'value': value,
                    'std_dev': iqr,
                    'n_runs': n_runs,
                    'setting': '',
                })

    pd.DataFrame(all_rows).to_csv(RESULTS_FILE, index=False)
