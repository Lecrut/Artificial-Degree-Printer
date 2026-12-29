"""Implement the proposed adaptive FedProx method: local SGD with proximal regularization toward the global model, with adaptive mu tuning based on inter-client weight drift."""
import copy
import numpy as np
from parameters import DRIFT_THRESHOLD, MU_ADJUSTMENT_FACTOR, MU_MAX, CONVERGENCE_THRESHOLD
from model import LogisticRegression
MIN_MU: float = 1e-06

def compute_convergence_round(accuracies: list[float], threshold: float) -> int:
    """Return the first 0-based index where accuracy >= threshold, or -1 if never reached."""
    for i, acc in enumerate(accuracies):
        if acc >= threshold:
            return i
    return -1

def train_fedprox(global_model: LogisticRegression, client_data: dict, test_data: dict, num_rounds: int, active_clients: list, lr: float, mu: float, local_epochs: int, batch_size: int, rng: np.random.Generator) -> dict:
    """Train the federated model using the adaptive FedProx algorithm and return the training history."""
    global_accuracies: list[float] = []
    global_losses: list[float] = []
    mu_history: list[float] = []
    drift_history: list[float] = []
    convergence_round: int = -1
    current_mu: float = mu
    for _round in range(num_rounds):
        mu_history.append(current_mu)
        global_snapshot_W = global_model.W.copy()
        global_snapshot_b = global_model.b.copy()
        local_models: dict = {}
        sample_counts: dict = {}
        max_drift: float = 0.0
        if len(active_clients) > 0:
            for client_idx in active_clients:
                client_entry = client_data[client_idx]
                if 'X' in client_entry:
                    X_train = client_entry['X']
                    y_train = client_entry['y']
                elif 'train' in client_entry:
                    X_train = client_entry['train']['X']
                    y_train = client_entry['train']['y']
                else:
                    X_train = np.array([])
                    y_train = np.array([], dtype=int)
                sample_counts[client_idx] = len(y_train)
                n_samples = sample_counts[client_idx]
                local_model = LogisticRegression(global_model.n_features, global_model.n_classes)
                local_model.W = global_snapshot_W.copy()
                local_model.b = global_snapshot_b.copy()
                if n_samples == 0:
                    local_models[client_idx] = {'W': local_model.W, 'b': local_model.b}
                    continue
                for epoch in range(local_epochs):
                    indices = rng.permutation(n_samples)
                    for batch_start in range(0, n_samples, batch_size):
                        batch_idx = indices[batch_start:batch_start + batch_size]
                        X_batch = X_train[batch_idx]
                        y_batch = y_train[batch_idx]
                        grad = local_model.gradient(X_batch, y_batch)
                        prox_W = current_mu * (local_model.W - global_snapshot_W)
                        prox_b = current_mu * (local_model.b - global_snapshot_b)
                        local_model.W = local_model.W - lr * (grad['W'] + prox_W)
                        local_model.b = local_model.b - lr * (grad['b'] + prox_b)
                local_models[client_idx] = {'W': local_model.W.copy(), 'b': local_model.b.copy()}
            if len(active_clients) >= 2:
                drift_values: list[float] = []
                for c in active_clients:
                    diff_W = local_models[c]['W'] - global_snapshot_W
                    diff_b = local_models[c]['b'] - global_snapshot_b
                    diff_concat = np.concatenate([diff_W.ravel(), diff_b.ravel()])
                    drift_values.append(float(np.linalg.norm(diff_concat)))
                if drift_values:
                    max_drift = max(drift_values)
        drift_history.append(max_drift)
        if max_drift > DRIFT_THRESHOLD:
            current_mu = current_mu * (1.0 + MU_ADJUSTMENT_FACTOR)
        else:
            current_mu = current_mu / (1.0 + MU_ADJUSTMENT_FACTOR)
        current_mu = max(0.0, min(MU_MAX, current_mu))
        if len(active_clients) > 0:
            total_samples = sum((sample_counts[c] for c in active_clients))
            if total_samples > 0:
                agg_W = np.zeros_like(global_model.W)
                agg_b = np.zeros_like(global_model.b)
                for c in active_clients:
                    w = sample_counts[c] / total_samples
                    agg_W += w * local_models[c]['W']
                    agg_b += w * local_models[c]['b']
                global_model.W = agg_W
                global_model.b = agg_b
        acc = global_model.accuracy(test_data['X'], test_data['y'])
        ls = global_model.loss(test_data['X'], test_data['y'])
        global_accuracies.append(acc)
        global_losses.append(ls)
        if convergence_round == -1 and acc >= CONVERGENCE_THRESHOLD:
            convergence_round = _round
    return {'global_accuracies': global_accuracies, 'global_losses': global_losses, 'mu_history': mu_history, 'drift_history': drift_history, 'convergence_round': convergence_round}
