"""Static, per-channel Z-score anomaly detector used as the baseline method: fits mean and standard deviation from training data and flags test points whose per-channel absolute Z-score exceeds a configurable threshold."""
import numpy as np
from parameters import Z_THRESHOLD

DEFAULT_Z_THRESHOLD: float = Z_THRESHOLD
DEFAULT_STD_DEV_EPS: float = 1e-10

class ZScoreDetector:
    """Per-channel Z-score anomaly detector that computes mean and standard deviation for each channel during fit and scores test samples by the maximum absolute per-channel Z-score."""
    threshold: float

    def __init__(self, threshold: float=DEFAULT_Z_THRESHOLD):
        """Initialise the detector with a Z-score threshold. Stores threshold as a float attribute. Does not compute any statistics; call fit() before score(). threshold must be a positive number; typical values are in [2.0, 4.0]. The DEFAULT_Z_THRESHOLD constant (imported from the parameters module) is used when no threshold is provided."""
        self.threshold: float = float(threshold)
        self._mean: np.ndarray | None = None
        self._std: np.ndarray | None = None

    def fit(self, data: np.ndarray) -> None:
        """Compute per-channel mean and standard deviation from the training data. data is a 2-D array of shape (n_samples, n_channels); each column is one channel (e.g. HR, SpO2). After fit, the detector stores the per-channel mean and standard deviation as private arrays of length n_channels. If any channel has zero variance in the training data, a small epsilon (DEFAULT_STD_DEV_EPS = 1e-10) is added to its standard deviation to prevent division by zero. Calling fit multiple times overwrites previous statistics. The data must contain at least one sample; an empty array raises ValueError."""
        data = np.asarray(data, dtype=np.float64)
        if data.ndim != 2:
            raise ValueError('data must be a 2-D array of shape (n_samples, n_channels)')
        if data.shape[0] == 0:
            raise ValueError('data must contain at least one sample')
        self._mean = np.mean(data, axis=0)
        self._std = np.std(data, axis=0, ddof=0)
        zero_mask = self._std < DEFAULT_STD_DEV_EPS
        if np.any(zero_mask):
            self._std[zero_mask] = DEFAULT_STD_DEV_EPS

    def score(self, data: np.ndarray) -> np.ndarray:
        """Return per-sample anomaly scores in the range [0, +inf). data is a 2-D array of shape (n_samples, n_channels). For each sample the function computes the per-channel Z-score as (x - mean_c) / std_c for every channel c, then takes the maximum absolute Z-score across channels as the anomaly score for that sample. The returned array has shape (n_samples,) and dtype float64. Scores above the configured threshold indicate anomaly. fit() must be called before score(); calling score() before fit raises RuntimeError. An empty array (n_samples == 0) returns an empty float64 array."""
        if self._mean is None or self._std is None:
            raise RuntimeError('fit() must be called before score().')
        data = np.asarray(data, dtype=np.float64)
        if data.ndim == 2 and data.shape[0] == 0:
            return np.empty(0, dtype=np.float64)
        z_scores = np.abs((data - self._mean) / self._std)
        return np.max(z_scores, axis=1)
