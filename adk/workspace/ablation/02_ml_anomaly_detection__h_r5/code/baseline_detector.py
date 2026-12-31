"""Implement the baseline Z-score anomaly detector that computes per-channel mean and standard deviation from training data, scores test time-steps as the maximum absolute Z-score across all channels, and thresholds the combined score to produce binary anomaly predictions."""
import numpy as np
from parameters import ZSCORE_THRESHOLD

class ZScoreDetector:
    """Baseline anomaly detector using per-channel Z-scores aggregated as the maximum absolute Z-score across all channels."""
    threshold: float

    def __init__(self, threshold: float=ZSCORE_THRESHOLD):
        """Initialize the Z-score detector with a decision threshold.

        Args:
            threshold: Cutoff above which a time-step is flagged as anomalous.
        """
        self.threshold: float = threshold
        self._fitted: bool = False
        self._channel_means: np.ndarray | None = None
        self._channel_stds: np.ndarray | None = None

    def fit(self, train_data: np.ndarray) -> None:
        """Fit the detector on anomaly-free training data.

        Computes per-channel mean and standard deviation from the training
        matrix. train_data is a 2D numpy array of shape (n_timesteps,
        n_channels) where each column represents one channel. After fitting,
        the detector stores channel_means and channel_stds as private
        attributes. If any channel has zero standard deviation, a small
        epsilon (1e-8) is used to avoid division by zero.

        Args:
            train_data: 2D array of shape (n_timesteps, n_channels).

        Raises:
            ValueError: If train_data is not 2D or has fewer than 2 time-steps.
        """
        if train_data.ndim != 2:
            raise ValueError(f'train_data must be a 2D array, got {train_data.ndim}D')
        if train_data.shape[0] < 2:
            raise ValueError(f'train_data must have at least 2 time-steps, got {train_data.shape[0]}')
        _EPS: float = 1e-08
        self._channel_means = np.mean(train_data, axis=0)
        self._channel_stds = np.std(train_data, axis=0, ddof=0)
        self._channel_stds = np.maximum(self._channel_stds, _EPS)
        self._fitted = True

    def predict_scores(self, test_data: np.ndarray) -> np.ndarray:
        """Compute anomaly scores for each time-step in test_data.

        Returns a 1D numpy array of shape (n_timesteps,) where each value
        is the maximum absolute Z-score across all channels for that time-step.

        Args:
            test_data: 2D array of shape (n_timesteps, n_channels).

        Returns:
            1D array of continuous anomaly scores.

        Raises:
            RuntimeError: If fit() has not been called.
            ValueError: If test_data has a different number of channels.
        """
        if not self._fitted:
            raise RuntimeError('Detector must be fitted before calling predict_scores. Call fit() first.')
        if self._channel_means is None or self._channel_stds is None:
            raise RuntimeError('Channel statistics are not initialized.')
        if test_data.shape[1] != self._channel_means.shape[0]:
            raise ValueError(f'test_data has {test_data.shape[1]} channels but the detector was fitted on {self._channel_means.shape[0]} channels')
        z_scores = np.abs((test_data - self._channel_means) / self._channel_stds)
        return np.max(z_scores, axis=1)

    def predict_labels(self, test_data: np.ndarray) -> np.ndarray:
        """Predict binary anomaly labels for each time-step in test_data.

        Returns a 1D numpy array of shape (n_timesteps,) with integer values
        0 (normal) or 1 (anomalous). A time-step is labeled anomalous if its
        maximum absolute Z-score (as returned by predict_scores) exceeds the
        detector's threshold.

        Args:
            test_data: 2D array of shape (n_timesteps, n_channels).

        Returns:
            1D array of binary labels (0 or 1).

        Raises:
            RuntimeError: If fit() has not been called.
            ValueError: If test_data has a different number of channels.
        """
        scores = self.predict_scores(test_data)
        return (scores > self.threshold).astype(int)
