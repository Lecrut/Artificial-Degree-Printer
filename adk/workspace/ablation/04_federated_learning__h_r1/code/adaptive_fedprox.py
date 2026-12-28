"""Implement Adaptive FedProx: derive the proximal parameter mu adaptively from a scaled, clamped function of the previous round's gradient disagreement, and execute one single-pass communication round (client selection, straggler simulation, adaptive-mu derivation, local training, weighted aggregation, and post-training disagreement computation)."""
import numpy as np
from client import local_train
from server import select_clients, simulate_stragglers, aggregate
from model import forward, cross_entropy_loss
from parameters import ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX, ADAPTIVE_MU_SCALE

def compute_gradient_disagreement(models: list[tuple[np.ndarray, np.ndarray]], W_global: np.ndarray, b_global: np.ndarray, weights: list[float]) -> float:
    """Compute the weighted mean L2 distance between each participating client's local model and the global model."""
    if not models:
        return 0.0
    distances: list[float] = []
    for W_i, b_i in models:
        d_w = np.linalg.norm(W_i - W_global, ord='fro')
        d_b = np.linalg.norm(b_i - b_global)
        distances.append(np.sqrt(d_w ** 2 + d_b ** 2))
    weight_sum = sum(weights)
    if weight_sum == 0.0:
        return float(np.mean(distances))
    total = sum((w * d for w, d in zip(weights, distances)))
    return float(total / weight_sum)

def adaptive_mu(disagreement: float) -> float:
    """Derive the proximal regularisation parameter mu from a gradient disagreement value."""
    raw = ADAPTIVE_MU_SCALE * disagreement
    return float(max(ADAPTIVE_MU_MIN, min(ADAPTIVE_MU_MAX, raw)))

def run_round(W: np.ndarray, b: np.ndarray, client_data: list[tuple[np.ndarray, np.ndarray]], n_clients: int, fraction: float, straggler_frac: float, lr: float, epochs: int, rng: np.random.Generator, disagreement_prev: float=0.0) -> tuple[np.ndarray, np.ndarray, float, float]:
    """Execute one full Adaptive FedProx communication round and return the updated global model together with the adaptive mu used and the post-training gradient disagreement."""
    active = select_clients(n_clients, fraction, rng)
    survivors = simulate_stragglers(active, straggler_frac, rng)
    mu_used = adaptive_mu(disagreement_prev)
    if not survivors:
        return (W.copy(), b.copy(), mu_used, 0.0)
    sizes = [float(len(client_data[idx][0])) for idx in survivors]
    if all((s == 0.0 for s in sizes)):
        return (W.copy(), b.copy(), mu_used, 0.0)
    base_seed = int(rng.integers(0, 2 ** 31))
    models: list[tuple[np.ndarray, np.ndarray]] = []
    weights: list[float] = []
    for i, idx in enumerate(survivors):
        if sizes[i] == 0.0:
            continue
        X_i, y_i = client_data[idx]
        seed = (base_seed + i) % 2 ** 31
        W_i, b_i = local_train(W, b, X_i, y_i, lr, epochs, mu_used, seed)
        models.append((W_i, b_i))
        weights.append(sizes[i])
    if not models:
        return (W.copy(), b.copy(), mu_used, 0.0)
    W_new, b_new = aggregate(models, weights)
    disagreement = compute_gradient_disagreement(models, W, b, weights)
    return (W_new, b_new, mu_used, disagreement)
