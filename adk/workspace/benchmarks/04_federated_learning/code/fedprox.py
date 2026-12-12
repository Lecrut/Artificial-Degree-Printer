"""Implements the FedProx algorithm with a configurable proximal regularization coefficient (fixed or adaptive based on gradient norm dynamics)."""
import numpy as np
from academic_blueprint import N_CLIENTS, N_FEATURES, N_CLASSES, ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, MU_FIXED, MU_ADAPTIVE_INITIAL, MU_ADAPTIVE_MIN, MU_ADAPTIVE_MAX, MU_ADAPTIVE_STEP, GRADIENT_NORM_THRESHOLD
from local_trainer import train_local
from server import aggregate, select_participants, compute_mean_gradient_norm, compute_weight_variance

def run_fedprox(client_data: list[dict[str, np.ndarray]], straggler_prob: float, seed: int, adaptive: bool) -> dict:
    """Runs the FedProx federated training loop for ROUNDS rounds and returns a results dictionary."""
    n_clients = len(client_data)
    initial_weights = np.zeros((N_FEATURES, N_CLASSES), dtype=np.float64)
    if n_clients == 0:
        return {'rounds': [float('inf')] * ROUNDS, 'final_loss': float('inf'), 'mean_gradient_norm': 0.0, 'weight_variances': [], 'mu_trajectory': [MU_FIXED if not adaptive else MU_ADAPTIVE_INITIAL] * ROUNDS}
    valid_indices: list[int] = []
    sample_counts: list[int] = []
    for i in range(n_clients):
        X = client_data[i]['X']
        y = client_data[i]['y']
        n_i = int(X.shape[0]) if X is not None and X.size > 0 else 0
        if n_i > 0:
            valid_indices.append(i)
            sample_counts.append(n_i)
    if len(valid_indices) == 0:
        return {'rounds': [float('inf')] * ROUNDS, 'final_loss': float('inf'), 'mean_gradient_norm': 0.0, 'weight_variances': [], 'mu_trajectory': [MU_FIXED if not adaptive else MU_ADAPTIVE_INITIAL] * ROUNDS}
    global_weights = initial_weights.copy()
    prev_weights: np.ndarray | None = None
    rounds_list: list[float] = []
    weight_variances: list[float] = []
    weight_updates: list[np.ndarray] = []
    mu_trajectory: list[float] = []
    current_loss = float('inf')
    current_mu = MU_ADAPTIVE_INITIAL if adaptive else MU_FIXED
    for r in range(ROUNDS):
        mu_trajectory.append(current_mu)
        participants = select_participants(N_CLIENTS, straggler_prob, seed + r)
        valid_set = set(valid_indices)
        active = [idx for idx in participants if idx in valid_set]
        if len(active) == 0:
            if current_loss < float('inf'):
                rounds_list.append(current_loss)
            if prev_weights is not None:
                weight_variances.append(compute_weight_variance(global_weights, prev_weights))
            continue
        local_models: list[np.ndarray] = []
        local_counts: list[int] = []
        round_loss = 0.0
        for idx in active:
            X = client_data[idx]['X']
            y = client_data[idx]['y']
            new_weights, loss = train_local(X, y, global_weights, current_mu, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, seed + r)
            local_models.append(new_weights)
            local_counts.append(int(X.shape[0]))
            round_loss += loss * local_counts[-1]
        new_global_weights = aggregate(local_models, local_counts)
        current_loss = round_loss / sum(local_counts)
        weight_delta = new_global_weights - global_weights
        weight_updates.append(weight_delta)
        if prev_weights is not None:
            weight_variances.append(compute_weight_variance(new_global_weights, prev_weights))
        if adaptive:
            mean_grad_norm = compute_mean_gradient_norm(weight_updates)
            if mean_grad_norm > GRADIENT_NORM_THRESHOLD:
                current_mu = min(current_mu + MU_ADAPTIVE_STEP, MU_ADAPTIVE_MAX)
            else:
                current_mu = max(current_mu - MU_ADAPTIVE_STEP, MU_ADAPTIVE_MIN)
        prev_weights = global_weights.copy()
        global_weights = new_global_weights
        rounds_list.append(current_loss)
    mean_gradient_norm = compute_mean_gradient_norm(weight_updates)
    final_loss = next((x for x in reversed(rounds_list) if x < float('inf')), float('inf'))
    return {'rounds': rounds_list, 'final_loss': final_loss, 'mean_gradient_norm': mean_gradient_norm, 'weight_variances': weight_variances, 'mu_trajectory': mu_trajectory}
