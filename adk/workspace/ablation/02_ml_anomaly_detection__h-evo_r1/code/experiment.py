"""Entrypoint that generates synthetic multichannel physiological telemetry, runs the random subspace ensemble detector and the Z-score baseline across all parameter settings and repetitions, and writes tidy results.csv with columns method, metric, value, std_dev, n_runs, setting."""
import os
import numpy as np
import pandas as pd
import parameters
from data_generator import generate_normal_data, inject_anomalies
from zscore_baseline import ZScoreDetector
from random_subspace_detector import RandomSubspaceDetector
from evaluator import evaluate, aggregate_results
METRICS: list[str] = ['auroc', 'auprc', 'f1_score', 'precision', 'recall']
RESULTS_FILENAME: str = 'results.csv'
METHOD_RANDOM_SUBSPACE: str = 'random_subspace'
METHOD_ZSCORE: str = 'zscore'
ANOMALY_RATE_KEY: str = 'anomaly_rate'
SUBSPACE_DIM_KEY: str = 'subspace_dim'
Z_THRESHOLD_KEY: str = 'z_threshold'

def run_experiment() -> None:
    """Run the full anomaly detection experiment and write tidy results to 'results.csv' in the workspace root."""
    smoke: bool = os.environ.get('SMOKE_RUN') == '1'
    n_samples: int = parameters.SMOKE_OVERRIDES['N_SAMPLES'] if smoke else parameters.N_SAMPLES
    n_repeats: int = parameters.SMOKE_OVERRIDES['N_REPEATS'] if smoke else parameters.N_REPEATS
    n_subspaces: int = parameters.SMOKE_OVERRIDES.get('N_SUBSPACES', parameters.N_SUBSPACES)
    anomaly_rate_levels: list[float] = parameters.SMOKE_OVERRIDES.get('ANOMALY_RATE_LEVELS', parameters.ANOMALY_RATE_LEVELS) if smoke else parameters.ANOMALY_RATE_LEVELS
    subspace_dim_levels: list[int] = parameters.SMOKE_OVERRIDES.get('SUBSPACE_DIM_LEVELS', parameters.SUBSPACE_DIM_LEVELS) if smoke else parameters.SUBSPACE_DIM_LEVELS
    z_threshold_levels: list[float] = parameters.SMOKE_OVERRIDES.get('Z_THRESHOLD_LEVELS', parameters.Z_THRESHOLD_LEVELS) if smoke else parameters.Z_THRESHOLD_LEVELS
    _seeds: list[int] = parameters.SEEDS if isinstance(parameters.SEEDS, list) else list(range(42, 42 + n_repeats))
    seeds: list[int] = _seeds[:n_repeats]
    collected_rows: list[dict] = []
    for anomaly_rate in anomaly_rate_levels:
        for subspace_dim in subspace_dim_levels:
            for seed in seeds:
                data, _ = generate_normal_data(parameters.N_CHANNELS, n_samples, seed)
                n_anomaly_samples = max(1, int(n_samples * anomaly_rate))
                rng = np.random.default_rng(seed)
                idx = rng.permutation(n_samples)
                anomaly_mask = np.zeros(n_samples, dtype=bool)
                anomaly_mask[idx[:n_anomaly_samples]] = True
                data_anom = inject_anomalies(data, anomaly_mask, parameters.ANOMALY_TYPE, 1.0, seed)
                labels = anomaly_mask.astype(int)
                setting = f'{ANOMALY_RATE_KEY}={anomaly_rate};{SUBSPACE_DIM_KEY}={subspace_dim}'
                detector = RandomSubspaceDetector(n_subspaces, subspace_dim, seed)
                detector.fit(data)
                rs_scores = detector.score(data_anom)
                rs_metrics = evaluate(rs_scores, labels)
                for metric_name in METRICS:
                    collected_rows.append({'method': METHOD_RANDOM_SUBSPACE, 'metric': metric_name, 'value': rs_metrics[metric_name], 'setting': setting})
    for anomaly_rate in anomaly_rate_levels:
        for seed in seeds:
            data, _ = generate_normal_data(parameters.N_CHANNELS, n_samples, seed)
            n_anomaly_samples = max(1, int(n_samples * anomaly_rate))
            rng = np.random.default_rng(seed)
            idx = rng.permutation(n_samples)
            anomaly_mask = np.zeros(n_samples, dtype=bool)
            anomaly_mask[idx[:n_anomaly_samples]] = True
            data_anom = inject_anomalies(data, anomaly_mask, parameters.ANOMALY_TYPE, 1.0, seed)
            labels = anomaly_mask.astype(int)
            setting = f'{ANOMALY_RATE_KEY}={anomaly_rate}'
            zscore_det = ZScoreDetector(threshold=parameters.Z_THRESHOLD)
            zscore_det.fit(data)
            zs_scores = zscore_det.score(data_anom)
            zs_metrics = evaluate(zs_scores, labels)
            for metric_name in METRICS:
                collected_rows.append({'method': METHOD_ZSCORE, 'metric': metric_name, 'value': zs_metrics[metric_name], 'setting': setting})
    for z_threshold in z_threshold_levels:
        for seed in seeds:
            data, _ = generate_normal_data(parameters.N_CHANNELS, n_samples, seed)
            n_anomaly_samples = max(1, int(n_samples * parameters.ANOMALY_RATE))
            rng = np.random.default_rng(seed)
            idx = rng.permutation(n_samples)
            anomaly_mask = np.zeros(n_samples, dtype=bool)
            anomaly_mask[idx[:n_anomaly_samples]] = True
            data_anom = inject_anomalies(data, anomaly_mask, parameters.ANOMALY_TYPE, 1.0, seed)
            labels = anomaly_mask.astype(int)
            setting = f'{Z_THRESHOLD_KEY}={z_threshold}'
            zscore_det = ZScoreDetector(threshold=z_threshold)
            zscore_det.fit(data)
            zs_scores = zscore_det.score(data_anom)
            zs_metrics = evaluate(zs_scores, labels)
            for metric_name in METRICS:
                collected_rows.append({'method': METHOD_ZSCORE, 'metric': metric_name, 'value': zs_metrics[metric_name], 'setting': setting})
    summary = aggregate_results(collected_rows, METRICS)
    df = pd.DataFrame(summary, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv(RESULTS_FILENAME, index=False)
