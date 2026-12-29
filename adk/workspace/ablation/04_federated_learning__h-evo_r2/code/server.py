"""Server-side aggregation logic for federated learning: client sampling, straggler selection, and weighted FedAvg averaging of client model weights."""
import numpy as np

def select_clients(n_clients: int, fraction: float, rng: np.random.Generator) -> list[int]:
    """Samples a subset of client indices without replacement, simulating partial participation in a communication round. Returns a sorted list of len(round(fraction * n_clients)) distinct integers in [0, n_clients). Deterministic when called with the same rng state. If fraction == 1.0, returns list(range(n_clients)). If n_clients == 0, returns an empty list. Raises ValueError if fraction is outside (0, 1]."""
    if fraction <= 0.0 or fraction > 1.0:
        raise ValueError(f'fraction must be in (0, 1], got {fraction}')
    if n_clients == 0:
        return []
    if fraction == 1.0:
        return list(range(n_clients))
    n_sampled = round(fraction * n_clients)
    indices = rng.choice(n_clients, size=n_sampled, replace=False)
    return sorted(indices.tolist())

def select_stragglers(active_clients: list[int], fraction: float, rng: np.random.Generator) -> list[int]:
    """Selects a random subset of the given active clients that become stragglers (fail to complete local training) in the current round. Returns an unsorted list of floor(fraction * len(active_clients)) indices drawn from active_clients without replacement. Deterministic when called with the same rng state. If fraction == 0.0, returns an empty list (no stragglers). If active_clients is empty, returns an empty list. Raises ValueError if fraction is outside [0, 1)."""
    if fraction < 0.0 or fraction >= 1.0:
        raise ValueError(f'fraction must be in [0, 1), got {fraction}')
    if not active_clients:
        return []
    n_stragglers = int(fraction * len(active_clients))
    if n_stragglers == 0:
        return []
    indices = rng.choice(len(active_clients), size=n_stragglers, replace=False)
    return [active_clients[i] for i in indices]

def aggregate(client_weights: list[np.ndarray], client_sizes: list[int]) -> np.ndarray:
    """Computes the size-weighted average of client weight matrices (FedAvg).

    Each element of client_weights is a 2-D np.ndarray of shape (n_features + 1, n_classes)
    representing one client's locally trained weight matrix (weights and bias stacked);
    client_sizes[i] is the number of local samples for client i. Internally flattens each
    matrix, computes the weighted average over the flattened vectors using client_sizes
    as weights, then reshapes the result back to the original 2-D shape. Returns a single
    np.ndarray of that shape. When sum(client_sizes) == 0, returns a zero matrix of the
    same shape as client_weights[0]. Raises ValueError if client_weights and client_sizes
    have different lengths or if client_weights is empty.
    """
    if len(client_weights) == 0:
        raise ValueError('client_weights must be non-empty')
    if len(client_weights) != len(client_sizes):
        raise ValueError(f'Length mismatch: {len(client_weights)} weight matrices vs {len(client_sizes)} sizes')
    converted = [np.asarray(w, dtype=np.float64) for w in client_weights]
    weights_arr = np.stack(converted)
    shape = weights_arr.shape[1:]
    n_clients = weights_arr.shape[0]
    flat = weights_arr.reshape(n_clients, -1)
    sizes_arr = np.array(client_sizes, dtype=np.float64)
    total = sizes_arr.sum()
    if total == 0.0:
        return np.zeros(shape, dtype=np.float64)
    result = (sizes_arr[:, np.newaxis] * flat).sum(axis=0) / total
    return result.reshape(shape)
