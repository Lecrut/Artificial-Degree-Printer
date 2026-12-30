"""Simulate the federated server: client selection, straggler simulation, and sample-weighted aggregation of local client models."""
import numpy as np

def select_clients(n_clients: int, fraction_selected: float, seed: int) -> list[int]:
    """Return a sorted list of distinct client indices selected uniformly at random from range(n_clients) for one communication round.

    The number of clients selected is max(1, int(n_clients * fraction_selected)).
    A numpy Generator is created with the given seed for reproducibility.
    """
    if n_clients == 0:
        return []
    n_select = max(1, int(n_clients * fraction_selected))
    rng = np.random.default_rng(seed)
    selected = rng.choice(n_clients, size=n_select, replace=False)
    return sorted((int(i) for i in selected))

def apply_stragglers(selected: list[int], straggler_rate: float, seed: int) -> list[int]:
    """Return a sorted list of client indices that remain active after randomly dropping stragglers.

    At least one client always survives if any were selected.
    """
    if len(selected) == 0:
        return []
    if len(selected) <= 1:
        return list(selected)
    n_stragglers = int(len(selected) * straggler_rate)
    if n_stragglers == 0:
        return sorted(selected)
    max_stragglers = len(selected) - 1
    n_drop = min(n_stragglers, max_stragglers)
    rng = np.random.default_rng(seed)
    straggler_indices = rng.choice(len(selected), size=n_drop, replace=False)
    straggler_set = {int(idx) for idx in straggler_indices}
    active = [selected[i] for i in range(len(selected)) if i not in straggler_set]
    return sorted(active)

def aggregate(client_models: list[np.ndarray], client_indices: list[int], client_data: list[tuple[np.ndarray, np.ndarray]], global_weights: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Perform sample-weighted averaging of local models mapped by client index.

    client_models[i] corresponds to client_indices[i]; sample count for
    that client is len(client_data[client_indices[i]][0]).
    Returns (new_global_weights, client_n_samples).
    """
    if len(client_indices) == 0:
        return (global_weights, np.array([], dtype=np.float64))
    n_samples_list = np.array([float(len(client_data[k][0])) for k in client_indices], dtype=np.float64)
    n_total = float(np.sum(n_samples_list))
    if n_total == 0.0:
        return (global_weights, n_samples_list)
    new_global_weights = np.zeros_like(global_weights, dtype=np.float64)
    for pos in range(len(client_indices)):
        w = client_models[pos].astype(np.float64)
        new_global_weights += n_samples_list[pos] / n_total * w
    return (new_global_weights, n_samples_list)
