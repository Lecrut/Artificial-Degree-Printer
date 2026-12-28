"""Implement the FedAvg algorithm: one communication round consisting of client selection, straggler simulation, local training without proximal term (mu=0), and data-size-weighted aggregation."""
import numpy as np
from client import local_train
from server import select_clients, simulate_stragglers, aggregate

def run_round(W: np.ndarray, b: np.ndarray, client_data: list, n_clients: int, fraction: float, straggler_frac: float, lr: float, epochs: int, mu: float, rng: np.random.Generator) -> tuple:
    """Execute one FedAvg communication round and return the updated global model."""
    selected = select_clients(n_clients, fraction, rng)
    if not selected:
        return (W.copy(), b.copy())
    surviving = simulate_stragglers(selected, straggler_frac, rng)
    if not surviving:
        return (W.copy(), b.copy())
    models: list[tuple[np.ndarray, np.ndarray]] = []
    weights: list[float] = []
    for idx in surviving:
        X_i, y_i = client_data[idx]
        W_local, b_local = local_train(W, b, X_i, y_i, lr, epochs, mu, seed=-1)
        models.append((W_local, b_local))
        weights.append(float(len(X_i)))
    if not models:
        return (W.copy(), b.copy())
    if sum(weights) == 0:
        return (W.copy(), b.copy())
    W_new, b_new = aggregate(models, weights)
    return (W_new, b_new)
