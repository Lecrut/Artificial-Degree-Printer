"""Implements a univariate Z-score anomaly detector applied per channel with max-score aggregation, serving as the baseline method for comparison."""
import numpy as np

class ZScoreDetector:
    """Univariate Z-score anomaly detector that computes per-sample Z-scores for each channel independently and aggregates them by taking the maximum absolute Z-score across channels to produce a single anomaly score per sample."""
    fitted: bool = False

    def fit(self, signal: list[np.ndarray]) -> None:
        """Computes mean and sample standard deviation for each channel from the provided signal."""
        if not signal:
            raise ValueError('Signal must contain at least one channel.')
        means: list[np.ndarray] = []
        stds: list[np.ndarray] = []
        for channel in signal:
            if len(channel) < 1:
                raise ValueError('Each channel array must be non-empty (length >= 1).')
            means.append(np.mean(channel))
            stds.append(np.std(channel, ddof=1))
        self._means = means
        self._stds = stds
        self.fitted = True

    def compute_scores(self, signal: list[np.ndarray]) -> list[float]:
        """Computes an aggregated anomaly score for each sample position. The signal has the same shape as passed to fit: a list of numpy arrays, each of shape (n_samples,). For each channel the absolute Z-score |x - mean| / std is computed element-wise (if std is zero the Z-score is set to 0.0 for that channel). Across all channels the maximum absolute Z-score is taken per sample position. Returns a list of n_samples floats, each >= 0.0, where higher values indicate stronger anomaly evidence at that sample index. Requires fit to have been called; if not fitted raises RuntimeError. Expects n_channels and n_samples to match those seen during fit; a shape mismatch raises ValueError."""
        if not self.fitted:
            raise RuntimeError('Detector must be fitted before computing scores.')
        if len(signal) != len(self._means):
            raise ValueError(f'Expected {len(self._means)} channels but got {len(signal)}.')
        n_samples: int = len(signal[0])
        for i, channel in enumerate(signal):
            if len(channel) != n_samples:
                raise ValueError(f'Channel {i} has length {len(channel)}, expected {n_samples}.')
        max_scores: np.ndarray = np.zeros(n_samples, dtype=np.float64)
        for i, channel in enumerate(signal):
            std_i = float(self._stds[i])
            if std_i == 0.0:
                z_scores = np.zeros(n_samples, dtype=np.float64)
            else:
                z_scores = np.abs(np.asarray(channel, dtype=np.float64) - self._means[i]) / std_i
            np.maximum(max_scores, z_scores, out=max_scores)
        return [float(s) for s in max_scores]

    def predict(self, signal: list[np.ndarray], threshold: float) -> list[bool]:
        """Predicts anomaly labels for each sample. First calls compute_scores(signal) to get aggregated scores, then labels a sample as anomalous (True) if its score is greater than or equal to threshold, otherwise normal (False). Returns a list of n_samples booleans aligned with sample indices. The threshold is a non-negative float: a lower threshold yields more detections, a higher threshold fewer. Requires fit to have been called before predict; if not fitted raises RuntimeError."""
        scores: list[float] = self.compute_scores(signal)
        return [score >= threshold for score in scores]
