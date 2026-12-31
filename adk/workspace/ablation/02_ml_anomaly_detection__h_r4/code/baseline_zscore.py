"""Implements the static univariate Z-score anomaly detector that flags any sample where at least one channel's absolute Z-score exceeds the configured threshold, serving as the baseline for comparison against the RSSL ensemble detector."""
import numpy as np
from typing import Any

def detect(X: list, threshold: float) -> list[int]:
    """Applies the univariate Z-score anomaly detection rule to a multichannel signal matrix.

    Args:
        X: List of samples, each sample is a sequence of floats (n_samples, n_channels).
        threshold: Absolute Z-score threshold above which a sample is flagged.

    Returns:
        List of integers (0 or 1) of length n_samples.
    """
    X_arr = np.asarray(X, dtype=float)
    if X_arr.ndim == 0 or X_arr.shape[0] == 0:
        return []
    if X_arr.ndim == 1:
        X_arr = X_arr.reshape(-1, 1)
    n_samples = X_arr.shape[0]
    if n_samples == 1:
        return [0]
    mean = np.mean(X_arr, axis=0)
    std = np.std(X_arr, axis=0, ddof=0)
    z_scores = np.zeros_like(X_arr)
    nonzero_mask = std > 0
    z_scores[:, nonzero_mask] = (X_arr[:, nonzero_mask] - mean[nonzero_mask]) / std[nonzero_mask]
    abs_z = np.abs(z_scores)
    max_z_per_sample = np.max(abs_z, axis=1)
    return (max_z_per_sample > threshold).astype(int).tolist()
