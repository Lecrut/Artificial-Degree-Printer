"""Implements the proposed adaptive FedProx method where the proximal parameter mu_t is dynamically adjusted each round based on a normalized client-weight divergence metric computed on the server, clipped to a configurable range."""
import numpy as np
from fl_parameters import N_ROUNDS, N_CLIENTS, CLIENT_FRACTION, LOCAL_EPOCHS, LOCAL_LR, STRAGGLER_FRACTION, MU_MIN, MU_MAX, MU_SCALE_FACTOR
from local_model import LogisticModel, train_local
from server import select_clients, select_stragglers, aggregate


def compute_mu_adaptive(global_weights: np.ndarray, client_weights_list: list[np.ndarray], client_sizes_list: list[int]) -> float:
    """Computes the adaptive proximal parameter mu_t using a normalized client-weight divergence metric."""
    if len(client_weights_list) == 0:
        return float(MU_MIN)
    global_flat = global_weights.flatten()
    distances: list[float] = []
    for i, cw in enumerate(client_weights_list):
        if i >= len(client_sizes_list) or client_sizes_list[i] <= 0:
            continue
        client_flat = cw.flatten()
        dist = float(np.linalg.norm(client_flat - global_flat))
        distances.append(dist)
    if not distances:
        return float(MU_MIN)
    median_distance = float(np.median(distances))
    raw_mu = median_distance * MU_SCALE_FACTOR
    mu_t = float(np.clip(raw_mu, MU_MIN, MU_MAX))
    return mu_t


def run_adaptive_federation(client_data: list[tuple[np.ndarray, np.ndarray]], X_test: np.ndarray, y_test: np.ndarray, alpha: float, seed: int) -> dict:
    """Orchestrates a full Adaptive FedProx federated learning simulation."""
    rng = np.random.default_rng(seed)
    global_model = LogisticModel()
    global_weights = global_model.weights.copy()
    mu_t = float(MU_MIN)
    test_accuracies: list[float] = []
    mu_values: list[float] = []
    for _round in range(N_ROUNDS):
        selected = select_clients(N_CLIENTS, CLIENT_FRACTION, rng)
        stragglers = set(select_stragglers(selected, STRAGGLER_FRACTION, rng))
        participating = [idx for idx in selected if idx not in stragglers]
        if len(participating) == 0:
            mu_t = float(MU_MIN)
            eval_model = LogisticModel(weights=global_weights)
            pred = eval_model.predict(X_test)
            acc = float(np.mean(pred == y_test))
            test_accuracies.append(acc)
            mu_values.append(mu_t)
            continue
        client_post_weights: list[np.ndarray] = []
        client_sizes: list[int] = []
        for idx in participating:
            X_i, y_i = (client_data[idx][0], client_data[idx][1])
            model_i = LogisticModel(weights=global_weights.copy())
            w_i = train_local(model_i, X_i, y_i, LOCAL_EPOCHS, LOCAL_LR, global_weights=global_weights, mu=mu_t)
            client_post_weights.append(w_i)
            client_sizes.append(len(y_i))
        mu_t = compute_mu_adaptive(global_weights, client_post_weights, client_sizes)
        new_global_weights = aggregate(client_post_weights, client_sizes)
        global_weights = new_global_weights
        eval_model = LogisticModel(weights=global_weights)
        pred = eval_model.predict(X_test)
        acc = float(np.mean(pred == y_test))
        test_accuracies.append(acc)
        mu_values.append(mu_t)
    return {'method': 'adaptive_fedprox', 'alpha': alpha, 'seed': seed, 'test_accuracies': test_accuracies, 'final_accuracy': test_accuracies[-1], 'mu_values': mu_values}
