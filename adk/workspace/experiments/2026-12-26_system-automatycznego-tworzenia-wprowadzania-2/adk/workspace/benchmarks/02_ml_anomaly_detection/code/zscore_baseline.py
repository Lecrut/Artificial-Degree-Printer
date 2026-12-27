"""Implements a univariate Z-score anomaly detector applied per channel with max-aggregation across channels as a baseline method."""
import numpy as np
_STD_EPS = 1e-08

class ZScoreBaseline:
    """A univariate Z-score anomaly detector that computes per-channel mean and standard deviation from training data and aggregates via max absolute Z-score across channels."""
    threshold: float
    window: int

    def __init__(self, threshold: float, window: int) -> None:
        """Initialize the Z-score baseline detector. Stores the threshold value and the window parameter. threshold is the Z-score cutoff for flagging anomalies; window is accepted for interface consistency but per-channel global statistics are used for scoring."""
        self.threshold: float = threshold
        self.window: int = window

    def fit(self, train_data: np.ndarray) -> None:
        """Compute per-channel mean and standard deviation from the training data for use during scoring.

        train_data has shape (n_samples, n_channels). After fitting, internal
        statistics (per-channel mean and std) are stored and used by score().
        If a channel has zero standard deviation, it is replaced by a small
        constant to avoid division by zero. Calling fit multiple times overwrites
        previous statistics.
        """
        self._channel_mean: np.ndarray = np.mean(train_data, axis=0)
        self._channel_std: np.ndarray = np.std(train_data, axis=0)
        zero_mask = self._channel_std < _STD_EPS
        self._channel_std[zero_mask] = _STD_EPS

    def score(self, test_data: np.ndarray) -> list[float]:
        """Compute anomaly scores for each time step in test_data using per-channel Z-scores with max-aggregation.

        test_data has shape (n_samples, n_channels). For each channel, the Z-score
        at time t is computed as (x_t - channel_mean) / channel_std using the
        global statistics from fit(). The final score at each time step is the
        maximum absolute Z-score across all channels. Returns a list of floats of
        length n_samples, where each value is in [0, +inf). Higher values indicate
        stronger anomaly evidence. Requires fit() to have been called first; raises
        RuntimeError otherwise.
        """
        if not hasattr(self, '_channel_mean') or not hasattr(self, '_channel_std'):
            raise RuntimeError('fit() must be called before score().')
        z_scores = np.abs((test_data - self._channel_mean) / self._channel_std)
        scores = np.max(z_scores, axis=1)
        return scores.tolist()

    def predict(self, test_data: np.ndarray, threshold: float | None = None) -> list[int]:
        """Predict anomaly labels for each time step in test_data by comparing scores against the threshold.

        test_data has shape (n_samples, n_channels). Computes scores via score(),
        then labels each time step as 1 if its score exceeds the threshold, 0
        otherwise. Returns a list of ints (0 or 1) of length n_samples. If
        threshold is None, the instance-level self.threshold is used; otherwise
        the provided threshold overrides it.
        """
        if threshold is None:
            threshold = self.threshold
        scores = self.score(test_data)
        return [1 if s > threshold else 0 for s in scores]
