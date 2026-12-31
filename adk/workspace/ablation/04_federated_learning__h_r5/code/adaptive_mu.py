"""Compute the adaptive proximal coefficient mu for FedProx: measure weighted L2 deviation of client models from the global model and adjust mu multiplicatively within configurable bounds."""
import numpy as np

def compute_deviation(global_weights: np.ndarray, client_weights_list: list[np.ndarray], client_samples: list[int]) -> float:
    """Compute the sample-weighted mean L2 deviation of client weight vectors from the global weight vector. Each client's deviation is the Euclidean (L2) norm of the difference between its weight vector and the global weight vector. The returned value is the sum over clients of (n_i / sum(n_j)) * ||w_i - w_global||_2, where n_i is the number of samples on client i and the sum runs over all clients. Returns a non-negative float. If client_samples is empty or the total sample count is zero, returns 0.0. All weight arrays must have the same length (determined by N_CLASSES * N_FEATURES + N_CLASSES parameters of the logistic-regression model)."""
    if not client_samples:
        return 0.0
    total_samples = sum(client_samples)
    if total_samples == 0:
        return 0.0
    global_arr = np.asarray(global_weights, dtype=np.float64)
    weighted_deviation = 0.0
    for client_weights, n_i in zip(client_weights_list, client_samples):
        client_arr = np.asarray(client_weights, dtype=np.float64)
        l2_norm = float(np.linalg.norm(client_arr - global_arr))
        weighted_deviation += n_i / total_samples * l2_norm
    return weighted_deviation

def update_mu(current_mu: float, deviation: float, threshold: float, gamma: float, decay: float, mu_min: float, mu_max: float) -> float:
    """Adjust the proximal coefficient mu based on the measured client deviation relative to a threshold. If deviation > threshold, multiply current_mu by gamma (increase regularization when clients drift far from global). If deviation <= threshold, multiply current_mu by decay (reduce regularization when drift is manageable). The result is clamped to [mu_min, mu_max]. Returns the updated mu as a float. The function is deterministic: same inputs always produce the same output."""
    if deviation > threshold:
        new_mu = current_mu * gamma
    else:
        new_mu = current_mu * decay
    new_mu = max(mu_min, min(mu_max, new_mu))
    return float(new_mu)
