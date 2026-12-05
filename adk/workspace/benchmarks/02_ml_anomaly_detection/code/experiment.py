"""Orchestrates the anomaly detection experiment, executes the comparison between the baseline and proposed detectors, and records the aggregated metrics to a tidy CSV file."""
import numpy as np
import pandas as pd
from parameters import N_SEEDS, N_REPEATS
from data_generator import generate_dataset
from baseline_detector import ZScoreDetector
from proposed_detector import RandomSubspaceEnsemble
from evaluation import evaluate_predictions


def run_experiment() -> None:
    """Executes the full experimental protocol and writes the results to 'results.csv' in the current working directory. The protocol runs over all seeds defined in N_SEEDS and all repeats defined in N_REPEATS, comparing the performance of the 'ZScoreDetector' (method 'zscore') and 'RandomSubspaceEnsemble' (method 'ensemble'). For each run, it generates a synthetic dataset, fits the detectors (the ZScoreDetector requires no fit, while the ensemble is fit on a training window), and evaluates the predictions using the ground-truth anomaly labels. The function aggregates the metric results across all seeds and repeats, calculating the mean and standard deviation for each metric (f1_score, precision, recall, auc_roc). The generated CSV file has the columns: 'method' (string, the name of the detector), 'metric' (string, the name of the evaluated metric), 'value' (float, the mean value of the metric), 'std_dev' (float, the standard deviation across repeats), 'n_runs' (int, the number of experimental runs aggregated), and 'setting' (string, an empty string to denote the aggregate row over the entire experiment)."""
    metric_names: list[str] = ["f1_score", "precision", "recall", "auc_roc"]
    method_names: list[str] = ["zscore", "ensemble"]
    collected_metrics: dict[str, dict[str, list[float]]] = {m: {met: [] for met in metric_names} for m in method_names}

    total_runs: int = N_SEEDS * N_REPEATS

    for seed_idx in range(N_SEEDS):
        for repeat_idx in range(N_REPEATS):
            seed: int = seed_idx * N_REPEATS + repeat_idx
            dataset: dict = generate_dataset(seed)
            data: np.ndarray = dataset["data"]
            anomaly_positions: np.ndarray = dataset["anomaly_positions"]

            n_samples: int = data.shape[0]
            y_true: list[int] = [1 if i in set(anomaly_positions.tolist()) else 0 for i in range(n_samples)]

            baseline: ZScoreDetector = ZScoreDetector()
            baseline_preds: list[bool] = baseline.detect(data)
            baseline_scores: list[float] = [1.0 if p else 0.0 for p in baseline_preds]

            ensemble: RandomSubspaceEnsemble = RandomSubspaceEnsemble()
            ensemble.fit(data)
            ensemble_preds: list[bool] = ensemble.detect(data)
            ensemble_scores: list[float] = [1.0 if p else 0.0 for p in ensemble_preds]

            baseline_results: dict[str, float] = evaluate_predictions(y_true, baseline_scores)
            ensemble_results: dict[str, float] = evaluate_predictions(y_true, ensemble_scores)

            for met in metric_names:
                collected_metrics["zscore"][met].append(float(baseline_results[met]))
                collected_metrics["ensemble"][met].append(float(ensemble_results[met]))

    rows: list[dict[str, object]] = []
    for method in method_names:
        for met in metric_names:
            values: list[float] = collected_metrics[method][met]
            mean_val: float = float(np.mean(values)) if values else 0.0
            std_val: float = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
            rows.append({
                "method": method,
                "metric": met,
                "value": mean_val,
                "std_dev": std_val,
                "n_runs": total_runs,
                "setting": ""
            })

    df: pd.DataFrame = pd.DataFrame(rows, columns=["method", "metric", "value", "std_dev", "n_runs", "setting"])
    df.to_csv("results.csv", index=False)
