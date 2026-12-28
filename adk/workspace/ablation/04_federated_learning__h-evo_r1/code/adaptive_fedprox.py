"""Implement the Adaptive-FedProx method via a two-phase round: phase 1 collects per-client weight matrices with zero proximal weight, derives a round-level mu from weighted deviations, and phase 2 re-trains with that mu and aggregates."""
import numpy as np
from model import LogisticRegression
from federated import select_clients, simulate_stragglers, aggregate, local_train_fedavg, local_train_fedprox

def compute_adaptive_mu(client_weights: list[dict], w_global: np.ndarray, sample_weights: list[float], sensitivity: float) -> float:
    """Compute the adaptive proximal parameter mu as a function of the sample-weighted variance of client model weight deviations from the global model.

    Args:
        client_weights: List of dicts with key 'W' containing local weight matrices.
        w_global: Current global weight matrix of shape (n_features, n_classes).
        sample_weights: Proportional contribution weights per client in [0, 1].
        sensitivity: Non-negative scaling factor for the deviation measure.

    Returns:
        Non-negative float representing the adaptive proximal parameter.
    """
    if not client_weights or not sample_weights:
        return 0.0
    if sensitivity == 0.0:
        return 0.0
    weighted_deviation_sum = 0.0
    total_weight = 0.0
    for i, cw in enumerate(client_weights):
        if i >= len(sample_weights):
            break
        W_i = cw['W']
        deviation_sq = np.sum((W_i - w_global) ** 2)
        weighted_deviation_sum += sample_weights[i] * deviation_sq
        total_weight += sample_weights[i]
    if total_weight <= 0.0:
        return 0.0
    weighted_avg_deviation = weighted_deviation_sum / total_weight
    mu = sensitivity * weighted_avg_deviation
    return max(0.0, float(mu))

def adaptive_round(w_global: np.ndarray, b_global: np.ndarray, client_datasets: list[tuple[np.ndarray, np.ndarray]], test_data: tuple[np.ndarray, np.ndarray], n_epochs: int, batch_size: int, lr: float, sensitivity: float, client_fraction: float, dropout_rate: float, seed: int) -> dict:
    """Execute one complete federated learning round using the Adaptive-FedProx method via an explicit two-phase protocol. Does not delegate to federated_round."""
    n_clients = len(client_datasets)
    selected_indices = select_clients(n_clients, client_fraction, seed)
    n_selected = len(selected_indices)
    selected_datasets = [client_datasets[idx] for idx in selected_indices]
    straggler_results = simulate_stragglers(selected_datasets, dropout_rate, seed)
    participating_indices: list[int] = []
    participating_datasets: list[tuple[np.ndarray, np.ndarray]] = []
    for orig_idx, result in zip(selected_indices, straggler_results):
        if result is not None:
            participating_indices.append(orig_idx)
            participating_datasets.append(result)
    if not participating_datasets:
        return {'w_global': w_global, 'b_global': b_global, 'test_accuracy': 0.0, 'client_accuracies': [], 'client_losses': [], 'loss_variance': 0.0, 'adaptive_mu': 0.0, 'client_weights': [], 'n_participating': 0, 'n_selected': n_selected}
    n_features, n_classes = w_global.shape
    phase1_weights: list[dict] = []
    for X_i, y_i in participating_datasets:
        model = LogisticRegression(n_features, n_classes, seed)
        model.W = w_global.copy()
        model.b = b_global.copy()
        result = local_train_fedavg(model, (X_i, y_i), n_epochs, batch_size, lr, seed)
        phase1_weights.append({'W': result['W'], 'b': result['b']})
    client_sizes = [len(X_i) for X_i, _ in participating_datasets]
    total_samples = sum(client_sizes)
    sample_weights = [n / total_samples for n in client_sizes]
    adaptive_mu = compute_adaptive_mu(phase1_weights, w_global, sample_weights, sensitivity)
    phase2_weights: list[dict] = []
    client_losses: list[float] = []
    client_accuracies: list[float] = []
    X_test, y_test = test_data
    for orig_idx, (X_i, y_i) in zip(participating_indices, participating_datasets):
        model = LogisticRegression(n_features, n_classes, seed)
        model.W = w_global.copy()
        model.b = b_global.copy()
        phase2_seed = seed + 1 + orig_idx
        result = local_train_fedprox(model, (X_i, y_i), n_epochs, batch_size, lr, adaptive_mu, w_global, b_global, phase2_seed)
        phase2_weights.append({'W': result['W'], 'b': result['b']})
        eval_model = LogisticRegression(n_features, n_classes, seed)
        eval_model.W = result['W'].copy()
        eval_model.b = result['b'].copy()
        client_losses.append(eval_model.loss(X_i, y_i))
        _, probs_test = eval_model.forward(X_test)
        preds_test = np.argmax(probs_test, axis=1)
        client_accuracies.append(float(np.mean(preds_test == y_test)))
    aggregated = aggregate(phase2_weights, client_sizes)
    agg_model = LogisticRegression(n_features, n_classes, seed)
    agg_model.W = aggregated['W']
    agg_model.b = aggregated['b']
    _, probs = agg_model.forward(X_test)
    preds = np.argmax(probs, axis=1)
    test_accuracy = float(np.mean(preds == y_test))
    loss_variance = float(np.var(client_losses, ddof=0)) if client_losses else 0.0
    return {'w_global': aggregated['W'], 'b_global': aggregated['b'], 'test_accuracy': test_accuracy, 'client_accuracies': client_accuracies, 'client_losses': client_losses, 'loss_variance': loss_variance, 'adaptive_mu': adaptive_mu, 'client_weights': phase2_weights, 'n_participating': len(participating_datasets), 'n_selected': n_selected}
