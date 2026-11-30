"""Executes the main experiment comparing robust and baseline anomaly detectors, aggregating metrics into a CSV file."""
from data_generation import generate_data
from zscore_detector import ZscoreDetector
from random_subspace_detector import RandomSubspaceDetector
from evaluation import calculate_metrics
from research_parameters import N_RUNS, SEED, Z_THRESHOLD
import numpy as np
import pandas as pd

MAGNITUDE_MIN: float = 0.5
MAGNITUDE_MAX: float = 2.5
MAGNITUDE_STEP: float = 0.5

def run_experiment() -> None:
    """Executes the main sensitivity analysis experiment comparing robust and baseline anomaly detectors across varying anomaly magnitudes and aggregating results into a CSV file."""
    anomaly_magnitudes: list[float] = list(np.arange(MAGNITUDE_MIN, MAGNITUDE_MAX + MAGNITUDE_STEP, MAGNITUDE_STEP))
    metrics_list: list[str] = ['accuracy', 'precision', 'recall', 'f1_score']
    all_results: list[dict[str, float | str]] = []

    for magnitude in anomaly_magnitudes:
        for run_index in range(N_RUNS):
            current_seed: int = SEED + run_index
            data, ground_truth = generate_data(current_seed, magnitude)
            data_array: np.ndarray = np.asarray(data)
            ground_truth_list: list[int] = [int(bool(g)) for g in ground_truth]

            univariate_repr: np.ndarray = data_array.max(axis=1)
            zscore_detector: ZscoreDetector = ZscoreDetector(threshold=Z_THRESHOLD)
            z_predictions: list[int] = [int(bool(p)) for p in zscore_detector.detect(univariate_repr.tolist())]
            z_metrics: dict[str, float] = calculate_metrics(z_predictions, ground_truth_list)

            rsd_detector: RandomSubspaceDetector = RandomSubspaceDetector(seed=current_seed)
            rsd_predictions: list[int] = [int(bool(p)) for p in rsd_detector.detect(data_array.tolist())]
            rsd_metrics: dict[str, float] = calculate_metrics(rsd_predictions, ground_truth_list)

            for method_name, metrics_dict in [(f'zscore_mag{magnitude}', z_metrics), (f'ensemble_mag{magnitude}', rsd_metrics)]:
                for metric_name in metrics_list:
                    all_results.append({'method': method_name, 'metric': metric_name, 'value': metrics_dict[metric_name]})

    df: pd.DataFrame = pd.DataFrame(all_results)
    df = df.groupby(['method', 'metric'], as_index=False)['value'].agg(value='mean', std_dev='std', n_runs='count')
    df.to_csv('results.csv', index=False)
