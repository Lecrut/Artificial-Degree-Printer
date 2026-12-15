"""Implements the baseline rolling-window Z-score anomaly detector operating independently per channel, flagging timesteps where the absolute Z-score exceeds a configurable threshold."""
import numpy as np
from parameters import ROLLING_WINDOW, ZSCORE_THRESHOLD

class ZScoreDetector:
    """Rolling-window Z-score anomaly detector that computes per-channel statistics over a sliding window and flags anomalies where the absolute Z-score exceeds a configurable threshold."""
    rolling_window: int = ROLLING_WINDOW
    threshold: float = ZSCORE_THRESHOLD
    _channel_mean: np.ndarray | None = None
    _channel_std: np.ndarray | None = None

    def __init__(self, rolling_window: int, threshold: float) -> None:
        """Initialise the detector with a rolling window size and an absolute Z-score threshold.

    Args:
        rolling_window: Number of consecutive preceding timesteps used to
            estimate channel mean and standard deviation.
        threshold: Cutoff above which a Z-score magnitude is considered
            anomalous (typically 3.0).
    """
        self.rolling_window = rolling_window
        self.threshold = threshold
        self._channel_mean: np.ndarray | None = None
        self._channel_std: np.ndarray | None = None
        self._fit_data: np.ndarray | None = None

    def fit(self, data: np.ndarray) -> None:
        """Compute and store rolling-window mean and std from strictly preceding timesteps.

    For each timestep t the statistics are derived exclusively from data
    at indices [max(0, t - rolling_window), t - 1], so the current
    timestep is never included in its own statistics.  If data has fewer
    timesteps than rolling_window, statistics are set to zeros/ones
    (std clamped away from zero).  Calling fit multiple times overwrites
    previous statistics.
    """
        self._fit_data = data.copy()
        n_timesteps, n_channels = data.shape
        if n_timesteps < self.rolling_window:
            self._channel_mean = np.zeros(n_channels)
            self._channel_std = np.ones(n_channels)
            return
        self._channel_mean = np.zeros((n_timesteps, n_channels))
        self._channel_std = np.ones((n_timesteps, n_channels))
        for t in range(n_timesteps):
            start = max(0, t - self.rolling_window)
            if t == 0:
                self._channel_mean[t] = np.zeros(n_channels)
                self._channel_std[t] = np.ones(n_channels)
            else:
                window = data[start:t]
                self._channel_mean[t] = np.mean(window, axis=0)
                std = np.std(window, axis=0, ddof=0)
                self._channel_std[t] = np.maximum(std, 1e-08)

    def score(self, data: np.ndarray) -> np.ndarray:
        """Compute anomaly scores as the max absolute Z-score across channels.

    At each timestep t the Z-score for channel c is
    (data[t, c] - mean[t, c]) / std[t, c], where mean and std were
    stored during fit and depend only on strictly preceding timesteps.
    Returns a 1-D float array of shape (n_timesteps,) with the maximum
    absolute Z-score across all channels at each timestep.

    Raises:
        RuntimeError: If fit has not been called.
        ValueError: If data has a different number of channels than during fit.
    """
        if self._channel_mean is None or self._channel_std is None:
            raise RuntimeError('fit must be called before scoring.')
        channel_mean = self._channel_mean
        channel_std = self._channel_std
        n_timesteps, n_channels = data.shape
        if channel_mean.ndim == 1 and channel_mean.shape[0] != n_channels:
            raise ValueError(f'Data has {n_channels} channels but fit saw {channel_mean.shape[0]} channels.')
        if channel_mean.ndim == 2 and channel_mean.shape[1] != n_channels:
            raise ValueError(f'Data has {n_channels} channels but fit saw {channel_mean.shape[1]} channels.')
        if channel_mean.ndim == 1:
            z_scores = np.abs((data - channel_mean) / channel_std)
        else:
            n_fit = channel_mean.shape[0]
            if n_timesteps <= n_fit:
                z_scores = np.abs((data - channel_mean[:n_timesteps]) / channel_std[:n_timesteps])
            else:
                z_partial = np.abs((data[:n_fit] - channel_mean) / channel_std)
                z_tail = np.zeros((n_timesteps - n_fit, n_channels))
                trailing_fit = self._fit_data[-self.rolling_window:] if self._fit_data is not None else None
                for j in range(n_timesteps - n_fit):
                    global_idx = n_fit + j
                    end = global_idx
                    start = max(0, end - self.rolling_window)
                    if trailing_fit is not None and end <= trailing_fit.shape[0]:
                        window = np.vstack([trailing_fit[start:end], data[n_fit:n_fit + j + 1]])
                    else:
                        window = data[max(0, end - self.rolling_window):end]
                    mu = np.mean(window, axis=0)
                    sigma = np.maximum(np.std(window, axis=0, ddof=0), 1e-08)
                    z_tail[j] = np.abs((data[global_idx] - mu) / sigma)
                z_scores = np.vstack([z_partial, z_tail])
        max_z = np.max(z_scores, axis=1)
        return max_z
