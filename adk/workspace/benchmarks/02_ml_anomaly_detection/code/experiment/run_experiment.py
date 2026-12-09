"""Orchestrates the comparative anomaly detection experiment, evaluates the random subspace ensemble against the Z-score baseline, and writes the aggregated results to a CSV file."""
import numpy as np
import pandas as pd
from academic_blueprint.parameters import SEEDS, N_REPETITIONS
from data.synthetic_generator import generate_dataset
from models.zscore_detector import ZScoreDetector
from models.ensemble_detector import RandomSubspaceEnsemble
from evaluation.evaluator import evaluate_metrics

RESULTS_FILENAME: str = 'results.csv'


def run_experiment() -> None:
    """Executes the full research experiment, iterates over all seeds and repetitions, evaluates both detectors, and writes aggregated statistics to results.csv."""
    metrics_to_track: list[str] = ["f1_score", "precision", "recall"]
    results: dict[str, dict[str, list[float]]] = {
        "random_subspace_ensemble": {m: [] for m in metrics_to_track},
        "zscore_detector": {m: [] for m in metrics_to_track}
    }
    
    for current_seed in SEEDS:
        for _ in range(N_REPETITIONS):
            dataset: dict = generate_dataset(current_seed)
            signal: np.ndarray = dataset["signal"]
            ground_truth: list[int] = list(np.asarray(dataset["ground_truth"], dtype=int))
            
            # Evaluate RandomSubspaceEnsemble
            ensemble: RandomSubspaceEnsemble = RandomSubspaceEnsemble(seed=current_seed)
            ensemble_pred: list[bool] = ensemble.predict(signal)
            ensemble_pred_int: list[int] = [int(x) for x in ensemble_pred]
            ensemble_metrics: dict[str, float] = evaluate_metrics(ground_truth, ensemble_pred_int)
            
            # Evaluate ZScoreDetector
            # Instantiate fresh detector inside the loop to ensure stateless evaluation per repetition
            zscore: ZScoreDetector = ZScoreDetector()
            signal_1d: list[float] = np.mean(signal, axis=1).tolist()
            zscore_pred: list[bool] = zscore.predict(signal_1d)
            zscore_pred_int: list[int] = [int(x) for x in zscore_pred]
            zscore_metrics: dict[str, float] = evaluate_metrics(ground_truth, zscore_pred_int)
            
            for m in metrics_to_track:
                results["random_subspace_ensemble"][m].append(ensemble_metrics[m])
                results["zscore_detector"][m].append(zscore_metrics[m])
    
    rows: list[dict[str, object]] = []
    for method in results:
        for metric in metrics_to_track:
            values: np.ndarray = np.array(results[method][metric], dtype=float)
            rows.append({
                "method": method,
                "metric": metric,
                "value": float(np.mean(values)),
                "std_dev": float(np.std(values)),
                "n_runs": int(len(values))
            })
    
    df: pd.DataFrame = pd.DataFrame(rows)
    df.to_csv(RESULTS_FILENAME, index=False)
