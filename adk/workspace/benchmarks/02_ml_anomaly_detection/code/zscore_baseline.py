"""Implement a static one-dimensional Z-score baseline detector applied per channel, flagging anomalous time points via threshold comparison."""
from parameters import Z_THRESHOLD
import numpy as np
_Z_THRESHOLD_DEFAULT: float = Z_THRESHOLD

class ZScoreDetector:
    """Baseline anomaly detector computing per-channel Z-scores and flagging time points where any channel exceeds a configured threshold."""

    def __init__(self, threshold: float=_Z_THRESHOLD_DEFAULT, seed: int=0) -> None:
        """Initialize the detector with a Z-score threshold and a random seed. The threshold is stored internally as the default for subsequent detect/score calls. Stores `threshold` as `self._threshold` and `seed` as `self._seed` for reproducible per-run initialization."""
        self._threshold: float = threshold
        self._seed: int = seed

    def detect(self, data: np.ndarray, threshold: float | None=None) -> list[int]:
        """Detect anomalous time points in multi-channel data.

`data` has shape (SIGNAL_LENGTH, N_CHANNELS) — rows are time points, columns are channels.
For each channel independently, compute mean and standard deviation, then calculate
Z-scores: z_i = (x_i - mean) / std (std is population std, ddof=0). A time point is
flagged as anomalous if the absolute Z-score of **any** channel exceeds `threshold`.
Returns a list of length SIGNAL_LENGTH with 1 for anomalous time points and 0 for normal ones.
If all values in a channel are identical (std=0), that channel contributes no anomalies
(Z-scores treated as 0). The `threshold` parameter defaults to `self._threshold` (set in the constructor,
which in turn defaults to Z_THRESHOLD from parameters); callers may override per call. Edge case: empty data (0 rows) returns an empty list.
"""
        if threshold is None:
            threshold = self._threshold
        if data.shape[0] == 0:
            return []
        means = np.mean(data, axis=0)
        stds = np.std(data, axis=0, ddof=0)
        z_scores = np.zeros_like(data, dtype=float)
        non_zero_std = stds != 0
        z_scores[:, non_zero_std] = (data[:, non_zero_std] - means[non_zero_std]) / stds[non_zero_std]
        max_abs_z = np.max(np.abs(z_scores), axis=1)
        return (max_abs_z > threshold).astype(int).tolist()

    def score(self, data: np.ndarray) -> list[float]:
        """Compute an anomaly score for each time point. `data` has shape (SIGNAL_LENGTH, N_CHANNELS). For each channel, compute Z-scores (mean subtracted, divided by population std with ddof=0). The per-time-point score is the **maximum absolute Z-score across all channels** (no aggregation by median — the purpose says 'any single channel exceeds', so the max captures the worst deviation). Higher score means more anomalous. Returns a list of length SIGNAL_LENGTH with non-negative floats. If all values in a channel are identical (std=0), that channel's Z-score is 0 for every time point. Edge case: empty data (0 rows) returns an empty list."""
        if data.shape[0] == 0:
            return []
        means = np.mean(data, axis=0)
        stds = np.std(data, axis=0, ddof=0)
        z_scores = np.zeros_like(data, dtype=float)
        non_zero_std = stds != 0
        z_scores[:, non_zero_std] = (data[:, non_zero_std] - means[non_zero_std]) / stds[non_zero_std]
        return np.max(np.abs(z_scores), axis=1).tolist()
