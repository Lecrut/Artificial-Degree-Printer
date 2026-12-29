"""Implement the FedProx algorithm: one communication round identical to FedAvg but with a fixed proximal term mu that penalises local weight deviation from the global model."""
import numpy as np
from client import local_train
from server import select_clients, simulate_stragglers, aggregate

def run_round(W: np.ndarray, b: np.ndarray, client_data: list, n_clients: int, fraction: float, straggler_frac: float, lr: float, epochs: int, mu: float, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Execute a single FedProx communication round and return the updated global model."""
    if n_clients == 0 or len(client_data) == 0:
        return (W.copy(), b.copy())
    active = select_clients(n_clients, fraction, rng)
    survivors = simulate_stragglers(active, straggler_frac, rng)
    if len(survivors) == 0:
        return (W.copy(), b.copy())
    models: list[tuple[np.ndarray, np.ndarray]] = []
    weights: list[float] = []
    for idx in survivors:
        X_i, y_i = client_data[idx]
        seed_i = int(rng.integers(0, 2 ** 31))
        W_local, b_local = local_train(W, b, X_i, y_i, lr, epochs, mu, seed_i)
        models.append((W_local, b_local))
        weights.append(float(len(y_i)))
    if len(models) == 0:
        return (W.copy(), b.copy())
    W_new, b_new = aggregate(models, weights)
    return (W_new, b_new)
