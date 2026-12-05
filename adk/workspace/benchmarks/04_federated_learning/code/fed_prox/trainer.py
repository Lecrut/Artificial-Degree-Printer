"""Orchestrates the federated learning simulation rounds for FedProx and FedAvg, implementing the dynamic adaptive adjustment of the proximal coefficient in FedProx."""
from fed_prox.parameters import N_CLIENTS, N_ROUNDS, N_SAMPLES_PER_CLIENT, DIM_FEATURES, LAMBDA_D, LOCAL_EPOCHS, BATCH_SIZE, LEARNING_RATE, MU_INITIAL, MU_MIN, MU_MAX, MU_ADAPTIVE_COEF, STRAGGLER_RATE, AGGREGATION_THRESHOLD, N_TEST_SAMPLES, N_CLASSES
from fed_prox.data import generate_data, split_non_iid
from fed_prox.model import LogisticRegression
from fed_prox.server import select_clients, aggregate_prox, aggregate_avg
import numpy as np
_EPSILON: float = 1e-10

def compute_update_variance(weights_list: list[np.ndarray], global_weights: np.ndarray) -> float:
    """Computes the variance of local parameter updates relative to the global weights."""
    if not weights_list:
        return 0.0
    updates = []
    for local_weights in weights_list:
        update = local_weights - global_weights
        updates.append(update.flatten())
    updates_array = np.array(updates)
    mean_update = np.mean(updates_array, axis=0)
    squared_diffs = (updates_array - mean_update) ** 2
    variance = float(np.mean(squared_diffs))
    return variance

def run_simulation(method: str, seed: int) -> dict:
    """Runs a single federated learning simulation for N_ROUNDS rounds.

    The method parameter is either 'fedavg' or 'fedprox'. For 'fedprox', the
    proximal coefficient mu is adapted dynamically each round based on the variance
    of local updates using MU_ADAPTIVE_COEF, bounded by MU_MIN and MU_MAX.

    Returns a dict with keys 'test_loss_history' (a list of float test losses, one per round),
    'final_weights' (a 2D numpy array of the final global model weights), and
    'final_bias' (a 1D numpy array of the final global model bias).
    """
    X, y = generate_data(seed)
    client_data = split_non_iid(X, y, N_CLIENTS, LAMBDA_D, seed)
    X_test = X[:N_TEST_SAMPLES]
    y_test = y[:N_TEST_SAMPLES]
    rng = np.random.default_rng(seed)
    model = LogisticRegression(n_features=DIM_FEATURES)
    weights = rng.normal(0.0, 1.0, size=(N_CLASSES, DIM_FEATURES))
    bias = np.zeros(N_CLASSES)
    test_loss_history: list[float] = []
    mu: float = MU_INITIAL
    for round_idx in range(N_ROUNDS):
        round_seed = seed + round_idx
        participants = select_clients(N_CLIENTS, AGGREGATION_THRESHOLD, round_seed)
        local_weights_list: list[np.ndarray] = []
        local_bias_list: list[np.ndarray] = []
        for client_idx in participants:
            X_client, y_client = client_data[client_idx]
            client_seed = seed + round_idx * N_CLIENTS + client_idx
            local_weights, local_bias = model.fit(X_client, y_client, weights, bias, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, client_seed)
            local_weights_list.append(local_weights)
            local_bias_list.append(local_bias)
        if method.lower() == 'fedprox':
            update_variance = compute_update_variance(local_weights_list, weights)
            mu = MU_ADAPTIVE_COEF * update_variance
            mu = max(MU_MIN, min(MU_MAX, mu))
            for i in range(len(local_weights_list)):
                local_w = local_weights_list[i]
                local_b = local_bias_list[i]
                prox_grad_w = mu * (local_w - weights)
                prox_grad_b = mu * (local_b - bias)
                local_weights_list[i] = local_w - LEARNING_RATE * prox_grad_w
                local_bias_list[i] = local_b - LEARNING_RATE * prox_grad_b
            new_weights, new_bias = aggregate_prox(local_weights_list, weights, local_bias_list, bias, mu, len(participants))
        elif method.lower() == 'fedavg':
            new_weights, new_bias = aggregate_avg(local_weights_list, weights, local_bias_list, bias, len(participants))
        else:
            raise ValueError(f'Unknown method: {method}')
        weights = new_weights
        bias = new_bias
        logits = X_test @ weights.T + bias
        max_logits = np.max(logits, axis=1, keepdims=True)
        exp_logits = np.exp(logits - max_logits)
        probs = exp_logits / np.sum(exp_logits, axis=1, keepdims=True)
        clipped_probs = np.clip(probs, _EPSILON, 1.0)
        one_hot_y = np.zeros((X_test.shape[0], N_CLASSES))
        one_hot_y[np.arange(X_test.shape[0]), y_test] = 1.0
        loss_per_sample = -np.sum(one_hot_y * np.log(clipped_probs), axis=1)
        test_loss = float(np.mean(loss_per_sample))
        test_loss_history.append(test_loss)
    return {'test_loss_history': test_loss_history, 'final_weights': weights, 'final_bias': bias}
