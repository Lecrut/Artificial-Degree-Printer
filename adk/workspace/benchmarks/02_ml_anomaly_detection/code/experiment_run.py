"""Executes the full experimental loop: data generation, evaluation across all repetitions, and writes results.csv."""
from typing import List
import numpy as np
import pandas as pd
import parameters
from data_generation import generate_dataset, get_sample_level_labels, inject_anomalies
from evaluation import evaluate
_N_SAMPLES: int = 1000
_SPLIT_RATIO: int = 2

def run_experiment() -> None:
    """Executes the experimental loop for `parameters.N_REPETITIONS` times. In each repetition, sets the random state using the corresponding seed from `parameters.RANDOM_SEEDS`, generates a dataset via `generate_dataset(parameters.N_SAMPLES if hasattr(parameters, 'N_SAMPLES') else 500, parameters.N_CHANNELS, parameters.SEQ_LENGTH)`. Note: If `parameters.N_SAMPLES` is not available in the parameters module, it defaults to a safe experimental size. However, per correction instructions, this module should rely on centralized configuration. It injects anomalies using `inject_anomalies` with `parameters.ANOMALY_RATE` and `parameters.ANOMALY_AMPLITUDE`. Aggregates sample-level labels via `get_sample_level_labels`. Iterates over detector types 'zscore' and 'rsdet', calling `evaluate` with the current seeds, X_train, X_test, and y_true. Finally, computes mean and standard deviation for Accuracy, Precision, Recall, and F1-Score per method across repetitions and writes them to `results.csv`."""
    all_results: dict[tuple[str, str], list[float]] = {}
    for seed in parameters.RANDOM_SEEDS:
        np.random.seed(seed)
        n_samples: int = _N_SAMPLES
        X_clean, _ = generate_dataset(n_samples, parameters.N_CHANNELS, parameters.SEQ_LENGTH)
        X_anomalized, anomaly_mask = inject_anomalies(X_clean, parameters.ANOMALY_RATE, parameters.ANOMALY_AMPLITUDE)
        split_idx: int = n_samples // _SPLIT_RATIO
        X_train = X_anomalized[:split_idx]
        X_test = X_anomalized[split_idx:]
        y_true_sample_level = get_sample_level_labels(anomaly_mask, parameters.N_CHANNELS, parameters.SEQ_LENGTH)
        y_true = y_true_sample_level[split_idx:]
        if len(y_true) == 0:
            continue
        for method in ['zscore', 'rsdet']:
            metrics = evaluate(method, X_train, X_test, y_true)
            for metric_name, value in metrics.items():
                key: tuple[str, str] = (method, metric_name)
                if key not in all_results:
                    all_results[key] = []
                all_results[key].append(value)
    final_rows: List[dict[str, object]] = []
    for (method, metric), values in all_results.items():
        mean_val: float = float(np.mean(values))
        std_val: float = float(np.std(values))
        n_runs: int = len(values)
        final_rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs})
    df_final = pd.DataFrame(final_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs'])
    df_final.to_csv('results.csv', index=False)
