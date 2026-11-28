"""Implements the static univariate Z-score anomaly detector serving as the baseline comparison."""
import numpy as np
from params import Z_THRESHOLD

def detect_zscore(signal: np.ndarray) -> np.ndarray:
    """Computes a binary anomaly mask using the static univariate Z-score method. Expects a 2D array of shape (CHANNEL_COUNT, SEQUENCE_LENGTH). For each channel independently, it calculates the mean and standard deviation across all time steps, then flags any time step where the absolute z-score exceeds the module-level constant Z_THRESHOLD as an anomaly for that specific channel. The final output is a boolean array of shape (SEQUENCE_LENGTH,), where a value is True if at least one channel in that time step is flagged as anomalous, otherwise False. Handles zero variance by treating all values as non-anomalous."""
    mean: np.ndarray = np.mean(signal, axis=1)
    std: np.ndarray = np.std(signal, axis=1)
    safe_std: np.ndarray = np.where(std == 0, ZERO_TOLERANCE, std)
    z_scores: np.ndarray = np.abs((signal - mean[:, np.newaxis]) / safe_std[:, np.newaxis])
    return np.any(z_scores > Z_THRESHOLD, axis=0)
_ZERO_TOLERANCE: float = 1e-09
ZERO_TOLERANCE: float = 1e-09
