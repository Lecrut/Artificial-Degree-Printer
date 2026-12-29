"""Implements server-side federated learning primitives: client sampling, weighted aggregation by sample count, straggler simulation, and a ServerState class tracking global model weights and per-round history for a simulation loop."""
import numpy as np
from numpy.typing import NDArray
DEFAULT_CLIENT_FRACTION: float = 0.5
MAX_STRAGGLER_FRACTION: float = 0.5

class ServerState:
    """Tracks the global model state and per-round metric history across a federated learning simulation. Stores the current global weights, a history of weights and metrics per round, and provides reset and update operations."""
    global_weights: NDArray[np.float64]
    round_history: list[dict[str, float]]

    def reset(self, initial_weights: NDArray[np.float64]) -> None:
        """Resets the server state to the given initial global weights and clears all round history. After calling reset, round_history is an empty list and global_weights is a copy of initial_weights. The caller supplies initial_weights (e.g., zeros or random init); this method does not generate them."""
        self.global_weights = initial_weights.copy()
        self.round_history = []

    def update(self, new_weights: NDArray[np.float64], round_metrics: dict[str, float]) -> None:
        """Records one completed round: sets global_weights to new_weights (stored as a copy) and appends round_metrics to round_history. The round_metrics dict is expected to carry at least keys 'test_accuracy' (float), 'client_loss_variance' (float), and 'n_active_clients' (float); additional keys are allowed. After the call, len(round_history) equals the number of completed rounds. Calling update before reset raises a RuntimeError."""
        if not hasattr(self, 'global_weights') or not hasattr(self, 'round_history'):
            raise RuntimeError('ServerState.update called before reset. Call reset() first.')
        self.global_weights = new_weights.copy()
        self.round_history.append(dict(round_metrics))

def sample_clients(n_clients: int, fraction: float, rng: np.random.Generator) -> list[int]:
    """Randomly selects a subset of client IDs without replacement. Returns a sorted list of unique integer client IDs in [0, n_clients). The number of selected clients equals int(n_clients * fraction), minimum 1. If fraction >= 1.0, returns all client IDs [0, n_clients). If n_clients is 0, returns an empty list. Two calls with the same rng state return the same selection."""
    if n_clients == 0:
        return []
    if fraction >= 1.0:
        return list(range(n_clients))
    n_select = max(1, int(n_clients * fraction))
    n_select = min(n_select, n_clients)
    indices = rng.choice(n_clients, size=n_select, replace=False)
    return sorted((int(i) for i in indices))

def aggregate(updates: list[NDArray[np.float64]], weights_sizes: list[int], global_weights: NDArray[np.float64]) -> NDArray[np.float64]:
    """Computes the weighted average of client model weight arrays, where each client's contribution is weighted by its local sample count relative to the total. Returns an ndarray of the same shape and dtype as global_weights (and each element of updates). If updates is empty, returns global_weights unchanged (the global model is not modified). weights_sizes must have the same length as updates; if all weights_sizes are zero, falls back to unweighted (uniform) average."""
    if not updates:
        return global_weights.copy()
    valid = [u for u in updates if u.shape == global_weights.shape]
    valid_sizes = [s for u, s in zip(updates, weights_sizes) if u.shape == global_weights.shape]
    if not valid:
        return global_weights.copy()
    updates_arr = np.stack(valid, axis=0).astype(np.float64)
    total_size = sum(valid_sizes)
    if total_size == 0:
        result = np.mean(updates_arr, axis=0)
    else:
        sizes = np.array(valid_sizes, dtype=np.float64).reshape(-1, 1)
        result = np.sum(updates_arr * sizes, axis=0) / total_size
    return result.astype(np.float64)

def apply_stragglers(sampled_ids: list[int], straggler_fraction: float, rng: np.random.Generator) -> list[int]:
    """Simulates client dropout by randomly removing a configurable fraction of sampled clients. Returns a sorted list of client IDs that remain active (i.e., sampled_ids minus the stragglers). The number of removed clients equals int(len(sampled_ids) * straggler_fraction). If straggler_fraction is 0.0, returns sampled_ids unchanged. If straggler_fraction would remove all clients, at least one client is always retained (the last element of the original sampled_ids order). Edge case: if sampled_ids is empty, returns an empty list."""
    if not sampled_ids:
        return []
    if straggler_fraction == 0.0:
        return list(sampled_ids)
    n_total = len(sampled_ids)
    n_remove = int(n_total * straggler_fraction)
    n_remove = min(n_remove, n_total - 1)
    if n_remove == 0:
        return list(sampled_ids)
    remove_indices = rng.choice(n_total, size=n_remove, replace=False)
    remove_set = set((int(i) for i in remove_indices))
    active = [cid for idx, cid in enumerate(sampled_ids) if idx not in remove_set]
    return sorted(active)
