"""Orchestrates the full anomaly detection experiment across seeds and repetitions, aggregating results into a tidy CSV file for further analysis and plotting."""
from src.parameters import SEEDS, N_REPETITIONS, ENSEMBLE_SIZE, Z_THRESHOLD
from src.data_generator import generate_telemetry
from src.detectors import EnsembleDetector, ZScoreDetector
from src.evaluation import calculate_metrics
import pandas as pd

def run_experiment() -> None:
    """Executes the full experimental protocol. Iterates over all seeds in SEEDS and for each seed generates N_REPETITIONS synthetic datasets. For each dataset, runs both the proposed EnsembleDetector and the baseline ZScoreDetector, calculating the metrics F1_score, Sensitivity, and False_Positive_Rate for each. Aggregates the metrics across repetitions and seeds to compute the final mean and standard deviation. Writes the results to a file named 'results.csv' in the workspace root. The CSV contains columns: 'method' (the detector name, either 'ensemble' or 'zscore'), 'metric' (one of 'F1_score', 'Sensitivity', or 'False_Positive_Rate'), 'value' (the mean of the metric across all experiments), and 'std_dev' (the standard deviation of the metric)."""
    all_metrics: list[dict] = []
    for seed in SEEDS:
        for rep in range(N_REPETITIONS):
            signals, ground_truth = generate_telemetry(seed)
            ensemble_det = EnsembleDetector(n_subspaces=ENSEMBLE_SIZE, seed=seed)
            ensemble_preds = ensemble_det.detect(signals)
            ensemble_metrics = calculate_metrics(ensemble_preds, ground_truth)
            zscore_det = ZScoreDetector(threshold=Z_THRESHOLD)
            zscore_preds = zscore_det.detect(signals)
            zscore_metrics = calculate_metrics(zscore_preds, ground_truth)
            for metric_name, value in ensemble_metrics.items():
                all_metrics.append({'method': 'ensemble', 'metric': metric_name, 'value': value})
            for metric_name, value in zscore_metrics.items():
                all_metrics.append({'method': 'zscore', 'metric': metric_name, 'value': value})
    df = pd.DataFrame(all_metrics)
    grouped = df.groupby(['method', 'metric'])['value'].agg(['mean', 'std']).fillna(0.0).reset_index()
    grouped = grouped.rename(columns={'mean': 'value', 'std': 'std_dev'})
    grouped.to_csv('results.csv', index=False)
