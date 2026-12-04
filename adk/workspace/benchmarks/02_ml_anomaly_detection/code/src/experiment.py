"""Orchestrates the robust anomaly detection experiment, generating synthetic data, evaluating the ensemble and baseline detectors, and writing the aggregated results to a CSV file."""
import csv
from academic_blueprint.parameters import SEEDS, N_REPETITIONS, N_CHANNELS, N_ANOMALIES, N_ENSEMBLE_MEMBERS, SUBSPACE_RATIO, Z_THRESHOLD, ENSEMBLE_THRESHOLD
from src.synthetic_data import generate_data
from src.baseline_zscore import ZScoreDetector
from src.ensemble_detector import RandomSubspaceEnsemble
from src.evaluation import calculate_metrics

def run_experiment() -> None:
    """Executes the full experimental pipeline for all seeds in SEEDS. For each seed, it generates synthetic data and multi-channel ground truth. The multi-channel ground truth (a list of lists of integers) is aggregated into a sample-level binary list where a sample is considered anomalous (1) if any of its channels are anomalous, matching the prediction format of the detectors. It then evaluates the ZScoreDetector (method 'zscore') and the RandomSubspaceEnsemble (method 'ensemble') by running N_REPETITIONS experiments, calculating 'precision', 'recall', and 'f1' for each. The function writes the results to 'results.csv' in the workspace root with columns 'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'. Rows represent the aggregated results across all seeds and repetitions for each method and metric, with 'setting' left empty."""
    
    # Initialize accumulators for metrics: {method: {metric: [list of values]}}
    accumulators: dict[str, dict[str, list[float]]] = {
        'zscore': {'precision': [], 'recall': [], 'f1': []},
        'ensemble': {'precision': [], 'recall': [], 'f1': []}
    }

    for seed in SEEDS:
        # Generate data
        data, ground_truth = generate_data(seed)
        
        # Aggregate ground truth to sample level
        # y_true[i] = 1 if any channel in ground_truth[i] is 1
        y_true: list[int] = [int(any(gt_sample)) for gt_sample in ground_truth]

        for _rep in range(N_REPETITIONS):
            # Evaluate Z-score detector
            z_detector = ZScoreDetector(threshold=Z_THRESHOLD)
            y_pred_z = z_detector.predict(data)
            metrics_z = calculate_metrics(y_true, y_pred_z)
            
            for metric in ['precision', 'recall', 'f1']:
                accumulators['zscore'][metric].append(metrics_z[metric])

            # Evaluate Ensemble detector
            # The ensemble detector requires fit before predict.
            # The seed is used for reproducible subspace selection.
            ensemble_detector = RandomSubspaceEnsemble(
                n_members=N_ENSEMBLE_MEMBERS,
                subspace_ratio=SUBSPACE_RATIO,
                z_threshold=Z_THRESHOLD,
                ensemble_threshold=ENSEMBLE_THRESHOLD,
                seed=seed # Using the data generation seed for the ensemble seed ensures reproducibility per data instance
            )
            ensemble_detector.fit(data)
            y_pred_e = ensemble_detector.predict(data)
            metrics_e = calculate_metrics(y_true, y_pred_e)
            
            for metric in ['precision', 'recall', 'f1']:
                accumulators['ensemble'][metric].append(metrics_e[metric])

    # Write results to CSV
    with open('results.csv', mode='w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
        
        for method in accumulators:
            for metric, values in accumulators[method].items():
                if not values:
                    continue
                
                n_runs = len(values)
                mean_val = sum(values) / n_runs
                
                if n_runs > 1:
                    var = sum((x - mean_val) ** 2 for x in values) / (n_runs - 1)
                    std_val = var ** 0.5
                else:
                    std_val = 0.0
                
                # Format floats to 4 decimal places for consistency
                writer.writerow([
                    method,
                    metric,
                    f"{mean_val:.4f}",
                    f"{std_val:.4f}",
                    n_runs,
                    ""
                ])
