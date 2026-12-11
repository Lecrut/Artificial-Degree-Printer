"""Compute evaluation metrics from federated learning training histories including accuracy, convergence speed, client drift, and aggregate statistics across repetitions."""
import numpy as np
from parameters import ASYMPTOTIC_ACC_THRESHOLD

def compute_accuracy(history: list[dict]) -> float:
    """Return the final test accuracy from a single training history by reading the 'accuracy' key of the last dict in the list."""
    if not history:
        return 0.0
    last = history[-1]
    if not isinstance(last, dict) or 'accuracy' not in last:
        return 0.0
    return float(last['accuracy'])

def compute_convergence_rounds(history: list[dict], threshold: float) -> int:
    """Return the 0-based index of the first element in history at which the 'accuracy' value reaches or exceeds the given threshold."""
    for i, record in enumerate(history):
        if not isinstance(record, dict) or 'accuracy' not in record:
            continue
        if record['accuracy'] >= threshold:
            return i
    return -1

def compute_drift(client_models: list[np.ndarray], global_model: np.ndarray) -> float:
    """Return the mean L2 distance between each client model vector and the global model vector."""
    if not client_models or global_model.size == 0:
        return 0.0
    distances = [np.linalg.norm(cm - global_model) for cm in client_models]
    return float(np.mean(distances))

def aggregate_metrics(all_histories: list[list[dict]]) -> dict[str, float]:
    """Aggregate a list of training histories into summary statistics."""
    if not all_histories:
        return {'final_accuracy': 0.0, 'accuracy_std': 0.0, 'convergence_rounds': -1.0, 'client_drift': 0.0}
    final_accuracies = [compute_accuracy(h) for h in all_histories]
    convergence_results = [compute_convergence_rounds(h, ASYMPTOTIC_ACC_THRESHOLD) for h in all_histories]
    mean_acc = float(np.mean(final_accuracies))
    std_acc = float(np.std(final_accuracies, ddof=0)) if len(all_histories) >= 2 else 0.0
    converged_rounds = [r for r in convergence_results if r >= 0]
    mean_conv = float(np.mean(converged_rounds)) if converged_rounds else -1.0
    drift_values: list[float] = []
    for h in all_histories:
        if h:
            last = h[-1]
            if isinstance(last, dict) and 'drift' in last:
                drift_values.append(float(last['drift']))
    mean_drift = float(np.mean(drift_values)) if drift_values else 0.0
    return {'final_accuracy': mean_acc, 'accuracy_std': std_acc, 'convergence_rounds': mean_conv, 'client_drift': mean_drift}
