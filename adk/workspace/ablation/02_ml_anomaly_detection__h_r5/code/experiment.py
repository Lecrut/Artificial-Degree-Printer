"""Entrypoint that orchestrates the full anomaly-detection experiment across all repetitions and experimental conditions, writing tidy metric rows to results.csv."""
import pandas as pd
import numpy as np
import parameters as _params
from collections import defaultdict
from data_generator import generate_dataset
from baseline_detector import ZScoreDetector
from subspace_ensemble import RandomSubspaceEnsemble
from evaluator import compute_metrics
_N_REPETITIONS: int = _params.N_REPETITIONS
_TIMESTEPS: int = _params.TIMESTEPS
_ENSEMBLE_SIZE: int = _params.ENSEMBLE_SIZE
_SEEDS: list[int] = _params.SEEDS

def run_experiment() -> None:
    """Orchestrate the full experiment and write results.csv to the workspace root."""
    seeds: list[int] = _params.SEEDS[:_params.N_REPETITIONS]
    anomaly_types: list[str] = _params.ANOMALY_TYPE_LEVELS
    subspace_fraction_levels: list[float] = _params.SUBSPACE_FRACTION_LEVELS
    ensemble_size: int = _params.ENSEMBLE_SIZE
    threshold: float = _params.ZSCORE_THRESHOLD
    metric_keys: list[str] = ['f1_score', 'precision', 'recall', 'auroc']
    per_condition_rows: list[tuple[str, str, str, float]] = []
    for seed in seeds:
        for anomaly_type in anomaly_types:
            for subspace_fraction in subspace_fraction_levels:
                setting_str = f'anomaly_type={anomaly_type};subspace_fraction={subspace_fraction}'
                train_data, test_data, test_ground_truth = generate_dataset(seed=seed, anomaly_type=anomaly_type, subspace_fraction=subspace_fraction)
                zscore_det = ZScoreDetector(threshold=threshold)
                zscore_det.fit(train_data)
                zscore_scores = zscore_det.predict_scores(test_data)
                zscore_labels = zscore_det.predict_labels(test_data)
                zscore_metrics = compute_metrics(y_true=test_ground_truth, y_pred=zscore_labels, y_scores=zscore_scores)
                for mk in metric_keys:
                    per_condition_rows.append((setting_str, 'zscore', mk, float(zscore_metrics[mk])))
                rse_det = RandomSubspaceEnsemble(subsample_fraction=subspace_fraction, ensemble_size=ensemble_size, threshold=threshold)
                rse_det.fit(train_data)
                rse_scores = rse_det.predict_scores(test_data)
                rse_labels = rse_det.predict_labels(test_data)
                rse_metrics = compute_metrics(y_true=test_ground_truth, y_pred=rse_labels, y_scores=rse_scores)
                for mk in metric_keys:
                    per_condition_rows.append((setting_str, 'random_subspace', mk, float(rse_metrics[mk])))
    per_condition_records: list[dict[str, object]] = []
    for setting_str, method_name, metric_key, value in per_condition_rows:
        per_condition_records.append({'method': method_name, 'metric': metric_key, 'value': value, 'std_dev': '', 'n_runs': '', 'setting': setting_str})
    agg_groups: dict[tuple[str, str], list[float]] = defaultdict(list)
    for setting_str, method_name, metric_key, value in per_condition_rows:
        agg_groups[method_name, metric_key].append(value)
    agg_records: list[dict[str, object]] = []
    for (method_name, metric_key), values in agg_groups.items():
        arr = np.array(values)
        agg_records.append({'method': method_name, 'metric': metric_key, 'value': float(np.mean(arr)), 'std_dev': float(np.std(arr, ddof=0)), 'n_runs': len(values), 'setting': ''})
    agg_records.sort(key=lambda r: (str(r['method']), str(r['metric'])))
    all_records = agg_records + per_condition_records
    results_df = pd.DataFrame(all_records, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    results_df.to_csv('results.csv', index=False)
