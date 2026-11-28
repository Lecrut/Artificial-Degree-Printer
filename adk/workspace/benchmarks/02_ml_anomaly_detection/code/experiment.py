"""Module responsible for orchestrating the full anomaly detection experiment: running data generation, detection via baseline and proposed methods, computing metrics across repetitions, and persisting results to CSV."""
import numpy as np
import pandas as pd
from params import NUM_REPETITIONS, RANDOM_SEEDS, SUBSPACE_SIZE_RATIO
from data_generator import generate_signal
from detector_baseline import detect_zscore
from detector_proposed import detect_subspace_ensemble
from metrics import compute_metrics

def run_experiment() -> None:
    """Executes the full experiment loop. For each of NUM_REPETITIONS repetitions, iterates over every seed in RANDOM_SEEDS: generates synthetic telemetry using generate_signal(seed); applies baseline (detect_zscore) and proposed (detect_subspace_ensemble with n_estimators=len(RANDOM_SEEDS)) detectors; computes metrics via compute_metrics. Aggregates results across all runs (total = NUM_REPETITIONS * len(RANDOM_SEEDS)) and writes results.csv in the workspace root. The CSV contains columns: method ('baseline', 'proposed'), metric ('F1_score', 'Precision', 'Recall'), value (mean), std_dev (std dev), n_runs (total count). Each combination of method and metric appears exactly once."""
    METRIC_NAMES: list[str] = ['f1_score', 'precision', 'recall']
    CSV_METRIC_MAP: dict[str, str] = {
        'f1_score': 'F1_score',
        'precision': 'Precision',
        'recall': 'Recall'
    }

    all_baseline_metrics: dict[str, list[float]] = {k: [] for k in METRIC_NAMES}
    all_proposed_metrics: dict[str, list[float]] = {k: [] for k in METRIC_NAMES}

    # n_estimators for the proposed method is derived from the number of seeds 
    # to ensure consistent ensemble size relative to experimental design.
    N_ESTIMATORS: int = len(RANDOM_SEEDS)

    for _ in range(NUM_REPETITIONS):
        for seed in RANDOM_SEEDS:
            # Generate synthetic data with specific seed
            signal: np.ndarray
            gt_mask: np.ndarray
            signal, gt_mask = generate_signal(random_state=seed)

            # 1. Baseline Detection
            pred_baseline: np.ndarray = detect_zscore(signal=signal)
            metrics_baseline: dict[str, float] = compute_metrics(gt_mask=gt_mask, pred_mask=pred_baseline)
            
            for metric_name in METRIC_NAMES:
                all_baseline_metrics[metric_name].append(metrics_baseline[metric_name])

            # 2. Proposed Detection
            pred_proposed: np.ndarray = detect_subspace_ensemble(
                signal=signal, 
                n_estimators=N_ESTIMATORS
            )
            metrics_proposed: dict[str, float] = compute_metrics(gt_mask=gt_mask, pred_mask=pred_proposed)
            
            for metric_name in METRIC_NAMES:
                all_proposed_metrics[metric_name].append(metrics_proposed[metric_name])

    # Aggregation and Persistence
    n_runs: int = NUM_REPETITIONS * len(RANDOM_SEEDS)
    data_rows: list[list[str | float]] = []

    for method_name, values in [('baseline', all_baseline_metrics), ('proposed', all_proposed_metrics)]:
        for metric_name in METRIC_NAMES:
            vals: list[float] = values[metric_name]
            mean_val: float = float(np.mean(vals))
            # Use ddof=1 for sample standard deviation if n_runs > 1, else 0.0
            std_val: float = float(np.std(vals, ddof=1)) if n_runs > 1 else 0.0
            
            csv_metric_name: str = CSV_METRIC_MAP[metric_name]
            
            data_rows.append([
                method_name,
                csv_metric_name,
                mean_val,
                std_val,
                n_runs
            ])

    df: pd.DataFrame = pd.DataFrame(
        data_rows, 
        columns=['method', 'metric', 'value', 'std_dev', 'n_runs']
    )
    
    # Write to results.csv in the workspace root
    df.to_csv('results.csv', index=False)
