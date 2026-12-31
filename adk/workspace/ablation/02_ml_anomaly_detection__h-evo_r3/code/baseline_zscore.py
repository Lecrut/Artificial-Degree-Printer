"""Implement a static univariate Z-score anomaly detector that evaluates each channel independently and flags points exceeding a configurable threshold."""
import numpy as np

class ZScoreDetector:
    """Univariate Z-score anomaly detector: for each channel, compute the mean and standard deviation from training data and flag test points whose absolute Z-score exceeds the configured threshold."""
    threshold: float

    def __init__(self, threshold: float):
        """Initialise the detector with the given Z-score threshold. *threshold* must be a positive float; a ValueError is raised if threshold is not strictly positive. The detector stores threshold as a public attribute and initialises internal statistics (per-channel mean and standard deviation) to None so that fit has not yet been called. No other computation occurs at construction time."""
        if threshold <= 0:
            raise ValueError(f'threshold must be strictly positive, got {threshold}')
        self.threshold: float = float(threshold)
        self._channel_mean: 'np.ndarray | None' = None
        self._channel_std: 'np.ndarray | None' = None

    def fit(self, train_data: list) -> None:
        """Learn per-channel mean and standard deviation from the training data.

    *train_data* is a list of dicts each containing key ``"signal"`` (a 2-D
    numpy array of shape (n_samples, n_channels)). The detector computes the
    mean and standard deviation (with ddof=0) for every channel across all
    samples from all dictionaries and stores them internally. If train_data
    is empty or contains no entries with a non-empty ``"signal"`` array, a
    ValueError is raised. Calling fit again replaces the previously learned
    statistics.
    """
        signals: list = [entry['signal'] for entry in train_data if 'signal' in entry and isinstance(entry['signal'], np.ndarray) and (entry['signal'].size > 0)]
        if not signals:
            raise ValueError("train_data contains no non-empty 'signal' arrays")
        combined: np.ndarray = np.concatenate(signals, axis=0)
        self._channel_mean = np.mean(combined, axis=0)
        self._channel_std = np.std(combined, axis=0, ddof=0)

    def predict(self, test_data: list) -> list:
        """Predict anomaly labels for each sample in *test_data*.

        Returns a list of integer arrays: one array of length n_samples per
        entry in test_data, with values in {0, 1}.
        """
        if self._channel_mean is None or self._channel_std is None:
            raise ValueError('fit has not been called')
        if not test_data:
            return []
        results: list = []
        for entry in test_data:
            if 'signal' not in entry or not isinstance(entry['signal'], np.ndarray) or entry['signal'].size == 0:
                results.append(np.empty(0, dtype=int))
                continue
            signal: np.ndarray = entry['signal']
            zero_mask: np.ndarray = self._channel_std == 0
            safe_std: np.ndarray = np.where(zero_mask, 1.0, self._channel_std)
            z_scores: np.ndarray = np.abs((signal - self._channel_mean) / safe_std)
            z_scores = np.where(zero_mask, 0.0, z_scores)
            max_z: np.ndarray = np.max(z_scores, axis=1)
            labels: np.ndarray = (max_z > self.threshold).astype(int)
            results.append(labels)
        return results

    def score_samples(self, test_data: list) -> list:
        """Return continuous anomaly scores for each sample in *test_data*. *test_data* has the same format as in predict (a list of dicts with key ``"signal"``, a 2-D numpy array). For every channel the absolute Z-score |(x - mean_c) / std_c| is computed (0 where std_c is zero). The anomaly score for a sample is the maximum absolute Z-score across all channels — a non-negative float. Returns a list of float arrays: one array of length n_samples per entry in test_data. Raises ValueError if fit has not been called. If test_data is empty, returns an empty list."""
        if self._channel_mean is None or self._channel_std is None:
            raise ValueError('fit has not been called')
        if not test_data:
            return []
        results: list = []
        for entry in test_data:
            if 'signal' not in entry or not isinstance(entry['signal'], np.ndarray) or entry['signal'].size == 0:
                results.append(np.empty(0, dtype=float))
                continue
            signal: np.ndarray = entry['signal']
            zero_mask: np.ndarray = self._channel_std == 0
            safe_std: np.ndarray = np.where(zero_mask, 1.0, self._channel_std)
            z_scores: np.ndarray = np.abs((signal - self._channel_mean) / safe_std)
            z_scores = np.where(zero_mask, 0.0, z_scores)
            max_z: np.ndarray = np.max(z_scores, axis=1)
            results.append(max_z.astype(float))
        return results
