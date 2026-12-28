"""Server-side federated learning logic: client sampling, straggler dropout simulation, and data-size-weighted model aggregation."""
import numpy as np

def select_clients(n_clients: int, fraction: float, rng: np.random.Generator) -> list[int]:
    """Randomly select a subset of client indices for the current communication round.

    Returns a list of unique integers drawn without replacement from
    {0, 1, …, n_clients − 1}, in arbitrary order.  The number of selected
    clients equals max(1, round(n_clients * fraction)); when fraction equals
    1.0 every client is returned (in a randomly permuted order).

    Args:
        n_clients: Total number of clients available.
        fraction: Fraction of clients to participate in the round.
        rng: NumPy random number generator for reproducibility.

    Returns:
        List of selected client indices.
    """
    if n_clients == 0:
        return []
    n_select = max(1, int(round(n_clients * fraction)))
    indices = rng.permutation(n_clients)[:n_select]
    return indices.tolist()

def simulate_stragglers(active: list[int], straggler_frac: float, rng: np.random.Generator) -> list[int]:
    """Simulate client dropout by removing a random fraction of currently active clients. Returns a sub-list of active whose length equals len(active) − floor(len(active) * straggler_frac), preserving the original relative order of surviving indices. When straggler_frac is 0.0 the full list is returned unchanged. When straggler_frac would remove every client (e.g. 1.0 or all but one), at least one client is guaranteed to remain, unless active is empty, in which case an empty list is returned."""
    if len(active) == 0:
        return []
    n_stragglers = int(len(active) * straggler_frac)
    n_stragglers = min(n_stragglers, len(active) - 1)
    if n_stragglers == 0:
        return list(active)
    straggler_indices = set(rng.choice(len(active), size=n_stragglers, replace=False).tolist())
    return [idx for i, idx in enumerate(active) if i not in straggler_indices]

def aggregate(models: list[tuple[np.ndarray, np.ndarray]], weights: list[float]) -> tuple[np.ndarray, np.ndarray]:
    """Perform data-size-weighted averaging of local client models into a single global model. models is a list of (W_i, b_i) tuples where W_i has shape (n_features, n_classes) and b_i has shape (n_classes,); all tuples must share the same shapes. weights is a list of non-negative floats of the same length as models, typically proportional to each client's local training-set size; they need not sum to 1.0 (they are normalised internally). Returns a single global (W, b) tuple whose shapes match those of the inputs. Internally, each weight is divided by the sum of all weights before the weighted sum is computed. Edge cases: if models is empty, raises ValueError; if all weights are zero, returns the unweighted arithmetic mean of the inputs."""
    if len(models) == 0:
        raise ValueError('Cannot aggregate an empty list of models.')
    if len(models) != len(weights):
        raise ValueError('Length of models and weights must match.')
    weight_sum = sum(weights)
    if weight_sum == 0.0:
        norm_weights = [1.0 / len(models)] * len(models)
    else:
        norm_weights = [w / weight_sum for w in weights]
    stacked = np.stack([np.asarray(W) for W, _ in models])
    bias_stacked = np.stack([np.asarray(b) for _, b in models])
    w_arr = np.asarray(norm_weights)
    W_global = np.tensordot(w_arr, stacked, axes=(0, 0))
    b_global = np.tensordot(w_arr, bias_stacked, axes=(0, 0))
    return (W_global, b_global)
