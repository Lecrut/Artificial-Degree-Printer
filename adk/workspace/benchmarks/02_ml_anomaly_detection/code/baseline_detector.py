"""Implements a static per-channel rolling Z-score anomaly detector serving as the baseline method for comparison."""
import numpy as np
from parameters import Z_SCORE_THRESHOLD, ROLLING_WINDOW

class ZScoreDetector:
    """Per-channel rolling Z-score anomaly detector with majority-vote aggregation across channels for multi-channel telemetry signals."""
    threshold: float
    rolling_window: int
    _rolling_mean: np.ndarray
    _rolling_std: np.ndarray
    _is_fitted: bool

    def __init__(self, threshold: float=Z_SCORE_THRESHOLD, rolling_window: int=ROLLING_WINDOW):
        """Initialises the detector with a decision threshold and rolling window size. threshold is the absolute Z-score beyond which a sample is considered anomalous per channel. rolling_window is the number of samples used for computing rolling mean and standard deviation along the time axis. Both parameters are stored as public attributes for later inspection. Private attributes _rolling_mean, _rolling_std and _is_fitted are initialised to None/None/False respectively."""
        self.threshold = threshold
        self.rolling_window = rolling_window
        self._rolling_mean = None
        self._rolling_std = None
        self._is_fitted = False

    def fit(self, signal: np.ndarray) -> None:
        """Computes and stores the rolling mean and rolling standard deviation for each channel along axis 1 (the time axis) of signal, which has shape (n_channels, n_samples). The resulting _rolling_mean and _rolling_std arrays each have shape (n_channels, n_samples). At each position t, the rolling statistics are computed over the preceding min(rolling_window, t) samples (indices max(0, t - rolling_window) to t - 1, excluding the current sample). For the very first sample (t=0), statistics are undefined and represented as NaN. For all positions t >= 1, statistics are computed over the available preceding samples (min_periods=1 behaviour). Sets _is_fitted to True. This method is designed for the fit-then-predict workflow on normal (anomaly-free) training data. Calling fit multiple times overwrites previously stored statistics."""
        n_channels, n_samples = signal.shape
        win = self.rolling_window
        _rolling_mean = np.full((n_channels, n_samples), np.nan, dtype=np.float64)
        _rolling_std = np.full((n_channels, n_samples), np.nan, dtype=np.float64)
        for ch in range(n_channels):
            row = signal[ch]
            prefix_sum = np.zeros(n_samples + 1, dtype=np.float64)
            prefix_sq_sum = np.zeros(n_samples + 1, dtype=np.float64)
            prefix_sum[1:] = np.cumsum(row)
            prefix_sq_sum[1:] = np.cumsum(row ** 2)
            for t in range(1, n_samples):
                actual_window = min(win, t)
                start = t - actual_window
                window_sum = prefix_sum[t] - prefix_sum[start]
                window_sq_sum = prefix_sq_sum[t] - prefix_sq_sum[start]
                mean_val = window_sum / actual_window
                _rolling_mean[ch, t] = mean_val
                variance = window_sq_sum / actual_window - mean_val ** 2
                variance = max(variance, 0.0)
                _rolling_std[ch, t] = np.sqrt(variance)
        self._rolling_mean = _rolling_mean
        self._rolling_std = _rolling_std
        self._is_fitted = True

    def predict(self, signal: np.ndarray) -> list[int]:
        """Returns a binary anomaly label list of length n_samples.

    For each time step a per-channel rolling Z-score is computed using
    the statistics stored by fit.  If |z| > threshold a channel flags
    the sample.  A strict-majority-vote rule aggregates across channels:
    a sample is labelled anomalous only when more than half of the
    channels flag it (flag_count > n_channels / 2); a tie is not
    anomalous.  A single-channel signal uses that channel's flag
    directly.  Raises RuntimeError if fit has not been called.
    """
        if not self._is_fitted:
            raise RuntimeError('Detector must be fitted before calling predict. Call fit() first.')
        n_channels, n_samples = signal.shape
        flags = np.zeros((n_channels, n_samples), dtype=np.int32)
        for ch in range(n_channels):
            mean = self._rolling_mean[ch]
            std = self._rolling_std[ch]
            valid = ~np.isnan(mean) & (std > 1e-10)
            z = np.zeros(n_samples, dtype=np.float64)
            z[valid] = (signal[ch][valid] - mean[valid]) / std[valid]
            flags[ch] = (np.abs(z) > self.threshold).astype(np.int32)
        if n_channels == 1:
            labels = flags[0].tolist()
        else:
            flag_count = flags.sum(axis=0)
            labels = (flag_count > n_channels / 2).astype(int).tolist()
        return labels
