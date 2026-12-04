"""Orchestrates the full experiment for anomaly detection, generating data, training detectors, computing metrics, and writing aggregated results to results.csv."""
import pandas as pd
import numpy as np
from src.parameters import N_SAMPLES, N_FEATURES, ANOMALY_RATES, N_SUBSPACES, SUBSPACE_DIMS, N_SEEDS, N_REPETITIONS
from src.data_generator import generate_telemetry
from src.baseline_detector import ZScoreDetector
from src.subspace_detector import SubspaceEnsemble
from src.evaluation import compute_metrics
SEED_REP_OFFSET: int = 10000
ENSEMBLE_SEED_OFFSET: int = 20000
MIN_SUBSPACE_DIM: int = 1

def run_experiment() -> None:
    """Runs the complete anomaly detection experiment. It iterates over all anomaly rates, seeds, and repetitions. For each configuration, it generates synthetic telemetry data, trains a ZScoreDetector (baseline) and a SubspaceEnsemble, and computes metrics (f1, precision, recall, auc) for both methods. The results are aggregated into a DataFrame and saved to 'results.csv' in the workspace root. The CSV file has columns 'method', 'metric', 'value', 'std_dev', 'n_runs', and 'setting'. The 'method' is 'zscore' or 'ensemble'. The 'metric' is one of 'f1', 'precision', 'recall', 'auc'. The 'setting' key is 'anomaly_rate' with the value of the current rate. The 'value' is the mean of the metric over all seeds and repetitions for that setting, and 'std_dev' is the standard deviation. The 'n_runs' is the number of total runs (seeds * repetitions). This function takes no arguments."""
    metrics_names: list[str] = ['f1', 'precision', 'recall', 'auc']
    all_values: dict[str, dict[str, list[float]]] = {'zscore': {m: [] for m in metrics_names}, 'ensemble': {m: [] for m in metrics_names}}
    per_rate_values: dict[float, dict[str, dict[str, list[float]]]] = {}
    for rate in ANOMALY_RATES:
        per_rate_values[rate] = {'zscore': {m: [] for m in metrics_names}, 'ensemble': {m: [] for m in metrics_names}}
    n_runs_per_rate: int = N_SEEDS * N_REPETITIONS
    total_runs: int = n_runs_per_rate * len(ANOMALY_RATES)
    for anomaly_rate in ANOMALY_RATES:
        for seed in range(N_SEEDS):
            for rep in range(N_REPETITIONS):
                z_seed: int = seed + rep * SEED_REP_OFFSET
                ens_seed: int = seed + rep * ENSEMBLE_SEED_OFFSET
                X, y = generate_telemetry(N_SAMPLES, N_FEATURES, anomaly_rate, z_seed)
                true_labels: list[int] = [int(v) for v in y]
                z_detector: ZScoreDetector = ZScoreDetector()
                z_detector.fit(X)
                z_pred: list[int] = z_detector.predict(X)
                z_metrics: dict[str, float] = compute_metrics(true_labels, z_pred)
                for m in metrics_names:
                    all_values['zscore'][m].append(float(z_metrics[m]))
                    per_rate_values[anomaly_rate]['zscore'][m].append(float(z_metrics[m]))
                e_detector: SubspaceEnsemble = SubspaceEnsemble(N_SUBSPACES, SUBSPACE_DIMS, ens_seed)
                e_detector.fit(X)
                e_pred: list[int] = e_detector.predict(X)
                e_metrics: dict[str, float] = compute_metrics(true_labels, e_pred)
                for m in metrics_names:
                    all_values['ensemble'][m].append(float(e_metrics[m]))
                    per_rate_values[anomaly_rate]['ensemble'][m].append(float(e_metrics[m]))
    records: list[dict[str, object]] = []
    for rate in ANOMALY_RATES:
        for method in ['zscore', 'ensemble']:
            for metric in metrics_names:
                values: list[float] = per_rate_values[rate][method][metric]
                records.append({'method': method, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values)), 'n_runs': n_runs_per_rate, 'setting': f'anomaly_rate={rate}'})
    for method in ['zscore', 'ensemble']:
        for metric in metrics_names:
            values: list[float] = all_values[method][metric]
            records.append({'method': method, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values)), 'n_runs': total_runs, 'setting': ''})
    df: pd.DataFrame = pd.DataFrame(records)
    df.to_csv('results.csv', index=False)
