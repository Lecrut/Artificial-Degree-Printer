"""Orchestrates the anomaly detection experiment by generating synthetic data, running detectors for all seeds and repeats, computing metrics, and saving results."""
import numpy as np
import pandas as pd
import research_parameters as rp
from data_generator import generate_data
from baseline_zscore import ZScoreDetector
from method_random_subspace import RandomSubspaceEnsemble
from sklearn.metrics import roc_auc_score, f1_score
_N_SEEDS_LOCAL: int = 1
_N_REPEATS_LOCAL: int = 1
_N_ESTIMATORS_LOCAL: int = 5
_N_SAMPLES_LOCAL: int = 100
_N_ANOMALIES_LOCAL: int = 10

def _compute_f1(scores: np.ndarray, labels: np.ndarray) -> float:
    """Computes the F1 score using the fixed Z_THRESHOLD as the decision boundary."""
    predictions = (scores >= rp.Z_THRESHOLD).astype(int)
    return float(f1_score(labels, predictions, zero_division=0))

def _compute_metrics(method_name: str, scores: np.ndarray, y_true: np.ndarray) -> tuple[float, float]:
    """Computes the AUC-ROC and F1 score for a single detector run."""
    auc = float(roc_auc_score(y_true, scores))
    f1 = _compute_f1(scores, y_true)
    return (auc, f1)

def run_experiment() -> None:
    """Runs the full experimental protocol using the configuration from research_parameters. For each seed in range(rp.N_SEEDS) and repeat in range(rp.N_REPEATS), it generates synthetic data using rp.SIGNAL_LENGTH, rp.N_CHANNELS, and rp.N_ANOMALIES. It fits the ZScoreDetector and RandomSubspaceEnsemble on the generated data and computes the AUC-ROC and F1-score for each method. The function writes results to results.csv in the current working directory with columns: method, metric, value, std_dev, n_runs, setting. The method names are 'zscore' and 'random_subspace', and the metrics are 'auc_roc' and 'f1_score'. Individual runs are not written to the CSV; only the aggregated statistics (mean and standard deviation) across all runs (N_SEEDS * N_REPEATS) for each method and metric are saved in rows with an empty 'setting' column."""
    total_runs: int = rp.N_SEEDS * rp.N_REPEATS
    all_values: dict[str, list[float]] = {'zscore_auc_roc': [], 'zscore_f1_score': [], 'random_subspace_auc_roc': [], 'random_subspace_f1_score': []}
    for seed_idx in range(rp.N_SEEDS):
        for repeat_idx in range(rp.N_REPEATS):
            run_seed: int = seed_idx * rp.N_REPEATS + repeat_idx
            X, y_true, _ = generate_data(n_samples=rp.SIGNAL_LENGTH, n_channels=rp.N_CHANNELS, n_anomalies=rp.N_ANOMALIES, seed=run_seed)
            z_detector = ZScoreDetector()
            z_detector.fit(X)
            z_scores = np.array(z_detector.predict_proba(X))
            z_auc = float(roc_auc_score(y_true, z_scores))
            z_f1 = _compute_f1(z_scores, y_true)
            all_values['zscore_auc_roc'].append(z_auc)
            all_values['zscore_f1_score'].append(z_f1)
            rs_ensemble = RandomSubspaceEnsemble()
            rs_ensemble.fit(X)
            rs_scores = np.array(rs_ensemble.predict_proba(X))
            rs_auc = float(roc_auc_score(y_true, rs_scores))
            rs_f1 = _compute_f1(rs_scores, y_true)
            all_values['random_subspace_auc_roc'].append(rs_auc)
            all_values['random_subspace_f1_score'].append(rs_f1)
    records: list[dict] = []
    for method in ['zscore', 'random_subspace']:
        for metric in ['auc_roc', 'f1_score']:
            key = f'{method}_{metric}'
            values = np.array(all_values[key])
            records.append({'method': method, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values)), 'n_runs': total_runs, 'setting': ''})
    df = pd.DataFrame(records)
    df = df[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    df.to_csv('results.csv', index=False)
