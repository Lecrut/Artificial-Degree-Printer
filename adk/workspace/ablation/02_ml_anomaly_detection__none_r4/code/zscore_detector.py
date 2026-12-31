"""Baseline one-dimensional Z-score anomaly detector that aggregates all channels per sample into a single scalar and assigns binary anomaly labels by threshold."""
import numpy as np

class ZScoreDetector:
    """A one-dimensional Z-score anomaly detector that reduces multi-channel data to a single scalar per sample (row-wise mean across channels) and produces binary anomaly labels by comparing the absolute Z-score to a threshold."""
    threshold: float

    def __init__(self, threshold: float):
        """Initialise the detector with a threshold. threshold is the absolute Z-score value at or above which a sample is classified as anomalous (binary label 1); typical values are between 2.0 and 3.0. The threshold is stored and used internally by score() to convert continuous Z-scores into binary labels. The detector is not fitted until fit() is called."""
        self.threshold: float = threshold
        self._fitted: bool = False

    def fit(self, X: np.ndarray) -> None:
        """Fit the detector on training data X of shape (n_samples, n_channels). Computes the row-wise mean (average across all channels for each sample) and stores the population mean and standard deviation of those row means as the reference distribution. Also stores per-channel means and per-channel population standard deviations for use by score_per_channel(). Calling fit a second time replaces all previously stored statistics. If X has zero rows, a ValueError is raised. If the standard deviation of the row means is zero, it is replaced by a small constant (1e-8) to avoid division by zero during scoring."""
        if X.shape[0] == 0:
            raise ValueError('X must have at least one row.')
        row_means = np.mean(X, axis=1)
        self._row_mean_mean = float(np.mean(row_means))
        self._row_mean_std = float(np.std(row_means))
        if self._row_mean_std == 0.0:
            self._row_mean_std = 1e-08
        self._channel_mean = np.mean(X, axis=0)
        self._channel_std = np.std(X, axis=0)
        self._n_channels = X.shape[1]
        self._fitted = True

    def score(self, X: np.ndarray) -> list[tuple[int, int]]:
        """Score each row of X (shape (n_samples, n_channels)) and return a list of tuples (sample_index, binary_label), where sample_index is the row index (int, starting from 0) and binary_label is 0 (normal) or 1 (anomaly). For each row the method computes the row-wise mean, converts it to a Z-score using the population mean and standard deviation stored by fit(), takes the absolute value |z|, and assigns binary_label = 1 if |z| >= self.threshold, else 0. The returned list has length equal to the number of rows in X and preserves row ordering (first element is (0, label_0), second is (1, label_1), etc.). This interface matches RandomSubspaceDetector.score() so the evaluator can treat both detectors uniformly. The detector must have been fitted before calling score; if fit() has not been called, a RuntimeError is raised. X must have the same number of channels as the training data; if the number of columns differs from what was seen during fit(), a ValueError is raised. Returns an empty list for an empty input array (zero rows)."""
        if not self._fitted:
            raise RuntimeError('Detector must be fitted before calling score().')
        if X.shape[1] != self._n_channels:
            raise ValueError(f'Expected {self._n_channels} channels, got {X.shape[1]}.')
        if X.shape[0] == 0:
            return []
        row_means = np.mean(X, axis=1)
        z_scores = np.abs((row_means - self._row_mean_mean) / self._row_mean_std)
        labels = (z_scores >= self.threshold).astype(int)
        return [(i, int(lbl)) for i, lbl in enumerate(labels)]

    def score_per_channel(self, X: np.ndarray) -> np.ndarray:
        """Compute per-sample, per-channel absolute Z-scores for X of shape (n_samples, n_channels) and return an array of shape (n_samples, n_channels). For each channel, the Z-score of a sample value is computed as (value - channel_mean) / channel_std, where channel_mean and channel_std are the mean and population standard deviation of that channel across all training samples stored during fit(). The absolute value is taken so every entry is >= 0. The detector must have been fitted before calling score_per_channel; if fit() has not been called, a RuntimeError is raised. X must have the same number of channels as the training data; a ValueError is raised otherwise. If a channel's training standard deviation is zero, it is replaced by 1e-8. Returns an array of shape (0, n_channels) for an empty input array."""
        if not self._fitted:
            raise RuntimeError('Detector must be fitted before calling score_per_channel().')
        if X.shape[1] != self._n_channels:
            raise ValueError(f'Expected {self._n_channels} channels, got {X.shape[1]}.')
        if X.shape[0] == 0:
            return np.empty((0, self._n_channels))
        safe_std = np.where(self._channel_std == 0.0, 1e-08, self._channel_std)
        z_scores = (X - self._channel_mean) / safe_std
        return np.abs(z_scores)

    def score_continuous(self, X: np.ndarray) -> np.ndarray:
        """Return a 1-D float64 array of per-sample absolute Z-scores for X of shape (n_samples, n_channels). For each row, compute the row-wise mean (average across channels), convert to a Z-score using the population mean and standard deviation stored by fit(), and take the absolute value |z|. The returned array has length equal to the number of rows in X, with values in [0, inf), one per row, preserving row ordering. This provides continuous anomaly scores suitable for computing AUROC and AUPRC metrics. The detector must have been fitted before calling score_continuous; if fit() has not been called, a RuntimeError is raised. X must have the same number of channels as the training data; if the number of columns differs from what was seen during fit(), a ValueError is raised. Returns an empty float64 array (shape (0,)) for an empty input array (zero rows). If the population standard deviation of row means was zero during fit(), it was replaced by 1e-8."""
        if not self._fitted:
            raise RuntimeError('Detector must be fitted before calling score_continuous().')
        if X.shape[1] != self._n_channels:
            raise ValueError(f'Expected {self._n_channels} channels, got {X.shape[1]}.')
        if X.shape[0] == 0:
            return np.empty(0, dtype=np.float64)
        row_means = np.mean(X, axis=1)
        z_scores = np.abs((row_means - self._row_mean_mean) / self._row_mean_std)
        return z_scores.astype(np.float64)
