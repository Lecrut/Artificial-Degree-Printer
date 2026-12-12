"""Implements the federated server: weighted aggregation of client models, straggler dropout simulation, and stability metrics (mean gradient norm, weight variance)."""
from typing import List
import numpy as np

def aggregate(models: List[np.ndarray], sample_counts: List[int]) -> np.ndarray:
    """Computes the sample-count-weighted average of client model weight arrays. Each element of `models` is a 2-D numpy array of shape (N_FEATURES, N_CLASSES) returned by a local trainer. Each element of `sample_counts` is an int >= 1 giving the number of local training samples that client contributed. Returns a numpy array of shape (N_FEATURES, N_CLASSES) whose each entry is sum(n_k * w_k) / sum(n_k). Both lists must have the same length >= 1; if empty, raises ValueError. If all sample_counts are zero, raises ValueError to avoid division by zero."""
    if len(models) == 0:
        raise ValueError('models list must have at least one element')
    if len(models) != len(sample_counts):
        raise ValueError('models and sample_counts must have the same length')
    total_samples: int = sum(sample_counts)
    if total_samples == 0:
        raise ValueError('sum of sample_counts must be positive to avoid division by zero')
    weighted_sum: np.ndarray = np.zeros_like(models[0], dtype=np.float64)
    for model, count in zip(models, sample_counts):
        weighted_sum += count * np.asarray(model, dtype=np.float64)
    return weighted_sum / total_samples

def select_participants(n_clients: int, straggler_prob: float, seed: int) -> List[int]:
    """Selects which clients participate in a round by independently keeping each client with probability (1 - straggler_prob). Uses numpy's default_rng seeded with `seed`. Returns a sorted list of client indices (ints in [0, n_clients)) that participate. The list may be empty if every client is a straggler. Calling twice with the same arguments returns the same list. straggler_prob must be in [0.0, 1.0]; n_clients must be >= 1."""
    if n_clients < 1:
        raise ValueError('n_clients must be >= 1')
    if not 0.0 <= straggler_prob <= 1.0:
        raise ValueError('straggler_prob must be in [0.0, 1.0]')
    rng = np.random.default_rng(seed)
    keep_mask = rng.random(n_clients) >= straggler_prob
    participants: List[int] = sorted((int(i) for i in range(n_clients) if keep_mask[i]))
    return participants

def compute_mean_gradient_norm(weight_updates: List[np.ndarray]) -> float:
    """Computes the mean L2 (Frobenius) norm of a sequence of global weight-delta arrays. Each element of `weight_updates` is a 2-D numpy array of shape (N_FEATURES, N_CLASSES) representing the difference w_t - w_{t-1} between consecutive global weight snapshots. Returns a non-negative float equal to the arithmetic mean of ||delta_k||_F over all deltas in the list. Returns 0.0 if the list is empty."""
    if len(weight_updates) == 0:
        return 0.0
    norms: List[float] = [float(np.linalg.norm(np.asarray(d, dtype=np.float64), ord='fro')) for d in weight_updates]
    return float(np.mean(norms))

def compute_weight_variance(weights: np.ndarray, prev_weights: np.ndarray) -> float:
    """Computes the mean squared element-wise difference between the current and previous global weight arrays, each a 2-D numpy array of shape (N_FEATURES, N_CLASSES). Returns a non-negative float equal to mean((w - w_prev)**2), i.e. the mean of squared element-wise differences across all entries. Returns 0.0 if both arrays are identical (zero element-wise differences). Both arrays must have the same shape."""
    w = np.asarray(weights, dtype=np.float64)
    wp = np.asarray(prev_weights, dtype=np.float64)
    if w.shape != wp.shape:
        raise ValueError('weights and prev_weights must have the same shape')
    diff = w - wp
    return float(np.mean(diff ** 2))
