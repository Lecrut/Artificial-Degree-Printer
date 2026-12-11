"""Orchestrates the full experiment loop: generates datasets, runs both detectors across repetitions and seeds, collects metrics, and writes results to CSV."""
import numpy as np
import pandas as pd
from parameters import N_CHANNELS, N_SAMPLES, N_ANOMALIES, ANOMALY_TYPES, NOISE_LEVEL, SIGNAL_FREQ_RANGE, RANDOM_SEED_BASE, N_REPETITIONS, Z_THRESHOLD, N_ESTIMATORS_SUBSPACE, SUBSPACE_DIM, FOREST_CONTAMINATION, SUBSPACE_SCORE_PERCENTILE
from data_generator import generate_multichannel_signal, generate_dataset
from baseline_detector import ZScoreDetector
from subspace_detector import RandomSubspaceDetector
from evaluation import aggregate_channel_labels, compute_all_metrics
RESULTS_FILENAME: str = 'results.csv'

def run_experiment() -> None:
    """Runs the complete anomaly detection experiment comparing both detectors across repetitions and writes results to results.csv."""
    clean_signal, _ = generate_dataset(N_CHANNELS, N_SAMPLES, 0, ANOMALY_TYPES, NOISE_LEVEL, SIGNAL_FREQ_RANGE, RANDOM_SEED_BASE)
    zscore_detector = ZScoreDetector()
    zscore_detector.fit(clean_signal)
    per_rep_rows: list[dict[str, str | float | int]] = []
    agg_values: dict[tuple[str, str], list[float]] = {}
    for rep in range(N_REPETITIONS):
        seed = RANDOM_SEED_BASE + rep
        signal, annotations = generate_dataset(N_CHANNELS, N_SAMPLES, N_ANOMALIES, ANOMALY_TYPES, NOISE_LEVEL, SIGNAL_FREQ_RANGE, seed)
        ground_truth = aggregate_channel_labels(annotations, N_CHANNELS, N_SAMPLES)
        zscore_bool_labels = zscore_detector.predict(signal, Z_THRESHOLD)
        zscore_labels = [int(b) for b in zscore_bool_labels]
        zscore_metrics = compute_all_metrics(zscore_labels, ground_truth)
        subspace_detector = RandomSubspaceDetector(N_ESTIMATORS_SUBSPACE, SUBSPACE_DIM, FOREST_CONTAMINATION, seed)
        stacked = np.stack(signal, axis=1)
        subspace_detector.fit(stacked)
        scores_list = subspace_detector.compute_scores(stacked)
        threshold = float(np.percentile(scores_list[0], SUBSPACE_SCORE_PERCENTILE))
        subspace_labels_arrays = subspace_detector.predict(stacked, threshold)
        subspace_labels = [int(x) for x in subspace_labels_arrays[0]]
        subspace_metrics = compute_all_metrics(subspace_labels, ground_truth)
        for metric_name, metric_value in zscore_metrics.items():
            per_rep_rows.append({'method': 'zscore', 'metric': metric_name, 'value': float(metric_value), 'std_dev': '', 'n_runs': 1, 'setting': ''})
            key = ('zscore', metric_name)
            if key not in agg_values:
                agg_values[key] = []
            agg_values[key].append(float(metric_value))
        for metric_name, metric_value in subspace_metrics.items():
            per_rep_rows.append({'method': 'random_subspace', 'metric': metric_name, 'value': float(metric_value), 'std_dev': '', 'n_runs': 1, 'setting': ''})
            key = ('random_subspace', metric_name)
            if key not in agg_values:
                agg_values[key] = []
            agg_values[key].append(float(metric_value))
    setting_str = f'n_channels={N_CHANNELS};n_samples={N_SAMPLES};n_anomalies={N_ANOMALIES};noise_level={NOISE_LEVEL}'
    all_rows: list[dict[str, str | float | int]] = list(per_rep_rows)
    for (method, metric), values in sorted(agg_values.items()):
        all_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=1)), 'n_runs': N_REPETITIONS, 'setting': setting_str})
    combined_df = pd.DataFrame(all_rows)
    combined_df.to_csv(RESULTS_FILENAME, index=False)
