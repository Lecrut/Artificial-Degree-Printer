"""Implements a static, univariate Z-score detector that serves as the performance baseline, learning statistics from training data."""
from academic_blueprint.parameters import N_CHANNELS, Z_THRESHOLD
import numpy as np

class ZScoreDetector:
    """A static anomaly detector based on univariate Z-score statistics."""
    means: np.ndarray
    stds: np.ndarray

    def __init__(self, data: list) -> None:
        """Learns per-channel mean and standard deviation from training samples of shape (N_TIMESTEPS, N_CHANNELS)."""
        if not data:
            raise ValueError('data must be a non-empty list of samples')
        arr = np.array(data, dtype=float)
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        elif arr.ndim == 3:
            arr = arr.reshape(-1, arr.shape[-1])
        self.means = arr.mean(axis=0)
        self.stds = arr.std(axis=0)
        zero_mask = self.stds == 0.0
        if np.any(zero_mask):
            self.stds = self.stds.copy()
            self.stds[zero_mask] = 1.0

    def predict(self, data: list) -> list:
        """Flags anomalous timesteps per sample; returns a list of int arrays of shape (N_TIMESTEPS,)."""
        if not data:
            return []
        labels: list = []
        for sample in data:
            arr = np.asarray(sample, dtype=float)
            if arr.ndim == 1:
                arr = arr.reshape(-1, 1)
            elif arr.ndim != 2:
                raise ValueError(f'sample must be 1-D or 2-D, got {arr.ndim}-D')
            z = np.abs((arr - self.means) / self.stds)
            max_z = np.max(z, axis=1)
            labels.append((max_z > Z_THRESHOLD).astype(int))
        return labels
