"""Orchestrates the full experiment by running multiple repetitions with different random seeds, generating data where detectors are fit on a separate clean reference dataset and scored on the full contaminated dataset, evaluating both detectors (including per-anomaly-type metrics), and writing aggregated results to results.csv."""
import pandas as pd
import numpy as np
from parameters import N_CHANNELS, N_TIMESTEPS, N_ANOMALY_FRAC, ANOMALY_TYPES, RANDOM_SUBSPACE_N_ESTIMATORS, RANDOM_SUBSPACE_FRACTION, LAG_WINDOW, ZSCORE_THRESHOLD, ROLLING_WINDOW, N_REPETITIONS, N_SEEDS, SCORE_AGGREGATION_METHOD, DETECTION_THRESHOLD_PERCENTILE
from data_generator import generate_dataset
from zscore_detector import ZScoreDetector
from random_subspace_detector import RandomSubspaceDetector
from evaluator import evaluate, per_type_metrics, aggregate_results
REFERENCE_LENGTH: int = max(2 * ROLLING_WINDOW, ROLLING_WINDOW + LAG_WINDOW + 1)
REF_SEED_OFFSET: int = 10000

def run_experiment() -> None:
    """Runs the full experiment and writes results.csv in the working directory. Conditions varied: none; a single configuration is used throughout, all values taken from parameters.py. The setting column is always empty.

    For each seed in range(N_SEEDS) and each repetition rep in range(N_REPETITIONS // N_SEEDS):

    Step 1 — Contaminated data generation: generates a synthetic dataset via generate_dataset(N_CHANNELS, N_TIMESTEPS, N_ANOMALY_FRAC, [t for t, _ in ANOMALY_TYPES], seed * N_REPETITIONS + rep) which returns (data, labels, type_labels). The data array has shape (N_TIMESTEPS, N_CHANNELS); labels is a 1-D binary array (0 = normal, 1 = anomalous); type_labels encodes the anomaly type using the fixed mapping 0 = none, 1 = spike, 2 = correlated, 3 = drift.

    Step 2 — Clean reference data generation: computes reference_length = max(2 * ROLLING_WINDOW, ROLLING_WINDOW + LAG_WINDOW + 1). Generates a separate clean reference dataset via generate_dataset(N_CHANNELS, reference_length, 0.0, [t for t, _ in ANOMALY_TYPES], seed * N_REPETITIONS + rep + 10000), extracting only the data array (the first element of the returned 3-tuple) as the clean training set for both detectors. This guarantees that the reference data contains no anomalies and is sufficiently long for the detectors' rolling windows to be fully populated, avoiding the numerical instability that would arise from fitting on a short anomalous-contaminated prefix.

    Step 3 — Detector fitting on clean reference data: fits both detectors exclusively on the clean reference data from Step 2 by calling ZScoreDetector(rolling_window=ROLLING_WINDOW, threshold=ZSCORE_THRESHOLD).fit(reference_data) and RandomSubspaceDetector(n_estimators=RANDOM_SUBSPACE_N_ESTIMATORS, subspace_fraction=RANDOM_SUBSPACE_FRACTION, lag_window=LAG_WINDOW, rolling_window=ROLLING_WINDOW, threshold=ZSCORE_THRESHOLD, aggregation=SCORE_AGGREGATION_METHOD).fit(reference_data). For the RandomSubspaceDetector, after construction and fit, reassigns the internal RNG to np.random.default_rng(seed * N_REPETITIONS + rep) to guarantee reproducible subspace selections before scoring.

    Step 4 — Scoring on full contaminated data: calls .score(data) on each detector using the full contaminated dataset from Step 1 (including anomalies), producing continuous anomaly scores of shape (N_TIMESTEPS,). Stores (data, labels, type_labels, zscore_scores, subspace_scores) for every repetition.

    Step 5 — Threshold computation: after all repetitions are scored, computes the detection threshold for each detector independently as the DETECTION_THRESHOLD_PERCENTILE-th percentile of all that detector's scores concatenated across all repetitions and seeds.

    Step 6 — Evaluation: for each repetition, evaluates global metrics (point_adjusted_f1, auc_roc, precision, recall) via evaluate(scores, labels, threshold) and per-anomaly-type metrics via per_type_metrics(scores, labels, type_labels, threshold), using the fixed type-label mapping (1 = spike, 2 = correlated, 3 = drift) shared with data_generator.py and evaluator.py. Collects per-repetition result dicts for each detector.

    Step 7 — Aggregation: calls aggregate_results to compute mean, std, and iqr across repetitions for each detector and each metric (both global and per-anomaly-type).

    Step 8 — Output: writes results.csv with columns: method (string, exactly 'random_subspace' or 'zscore' matching the hypothesis specification), metric (string, one of 'point_adjusted_f1', 'auc_roc', 'precision', 'recall', or per-type variants such as 'point_adjusted_f1_1', 'point_adjusted_f1_2', 'point_adjusted_f1_3' where the suffix is the integer anomaly type ID from the shared mapping 0=none, 1=spike, 2=correlated, 3=drift), value (float, the mean), std_dev (float, the standard deviation), n_runs (int, number of repetitions), setting (string, empty). Metrics named literally: 'point_adjusted_f1', 'auc_roc', 'precision', 'recall', measured for both methods 'random_subspace' and 'zscore'. Aggregate rows have empty setting.

    The function is the entrypoint; it requires no arguments and uses only parameters from parameters.py. Deterministic: given the same environment, two invocations produce identical results.csv because the dataset seed loop, the separate reference-data seed (offset by 10000), and explicit detector RNG re-seeding fully control all randomness."""
    raise NotImplementedError
