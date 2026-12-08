"""Orchestrates the experimental loop for anomaly detection, iterating through random seeds to generate synthetic data, transform it to the detector-compatible format, evaluate detectors, and aggregate their metrics into a tidy CSV file."""
import pandas as pd
import numpy as np
from academic_blueprint.parameters import N_SEEDS
from src.data_generator import generate_synthetic_data
from src.zscore_baseline import ZScoreDetector
from src.random_subspace_ensemble import RandomSubspaceEnsemble
from src.evaluation import calculate_metrics
METHOD_ZSCORE: str = 'zscore'
METHOD_RANDOM_SUBSPACE: str = 'random_subspace'

def run_experiment() -> None:
    """Executes the full experimental protocol.

    Iterates over N_SEEDS integers as random seeds.
    For each seed, it generates synthetic data using `generate_synthetic_data`.
    The telemetry and ground-truth labels are passed directly to the detectors,
    preserving their 2D structure for per-timestep anomaly detection.

    Predicted labels and ground-truth labels are flattened into 1D lists of integers
    to compute `F1_score`, `Precision`, and `Recall` using `calculate_metrics`.

    The metrics from all seeds are aggregated by computing the mean and standard deviation.
    The function writes the results to 'results.csv' in the current working directory.
    """
    metrics_by_method: dict[str, dict[str, list[float]]] = {METHOD_ZSCORE: {'F1_score': [], 'Precision': [], 'Recall': []}, METHOD_RANDOM_SUBSPACE: {'F1_score': [], 'Precision': [], 'Recall': []}}
    for seed in range(N_SEEDS):
        telemetry, ground_truth = generate_synthetic_data(seed)
        all_true_labels: list[int] = []
        for sample_truth in ground_truth:
            all_true_labels.extend([int(x) for x in np.asarray(sample_truth).flatten()])
        z_detector = ZScoreDetector(telemetry)
        z_pred = z_detector.predict(telemetry)
        z_pred_flat: list[int] = []
        for sample_pred in z_pred:
            z_pred_flat.extend([int(x) for x in np.asarray(sample_pred).flatten()])
        z_metrics = calculate_metrics(all_true_labels, z_pred_flat)
        for metric_name, val in z_metrics.items():
            if metric_name in metrics_by_method[METHOD_ZSCORE]:
                metrics_by_method[METHOD_ZSCORE][metric_name].append(val)
        rse_detector = RandomSubspaceEnsemble(telemetry, seed)
        rse_pred = rse_detector.predict(telemetry)
        rse_pred_flat: list[int] = []
        for sample_pred in rse_pred:
            rse_pred_flat.extend([int(x) for x in np.asarray(sample_pred).flatten()])
        rse_metrics = calculate_metrics(all_true_labels, rse_pred_flat)
        for metric_name, val in rse_metrics.items():
            if metric_name in metrics_by_method[METHOD_RANDOM_SUBSPACE]:
                metrics_by_method[METHOD_RANDOM_SUBSPACE][metric_name].append(val)
    rows: list[dict[str, object]] = []
    for method, metrics in metrics_by_method.items():
        for metric_name, values in metrics.items():
            mean_val = float(np.mean(values))
            std_val = float(np.std(values))
            rows.append({'method': method, 'metric': metric_name, 'value': mean_val, 'std_dev': std_val, 'n_runs': N_SEEDS})
    df = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)
