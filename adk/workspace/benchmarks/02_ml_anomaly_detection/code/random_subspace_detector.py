"""Implements the proposed random-subspace ensemble anomaly detector that aggregates per-subspace Z-score votes from multiple ZScoreDetector instances operating on random channel subsets into a unified binary anomaly decision."""
import numpy as np
from baseline_detector import ZScoreDetector
from parameters import Z_SCORE_THRESHOLD, ROLLING_WINDOW, N_ESTIMATORS, SUBSPACE_FRACTION

class RandomSubspaceDetector:
    """Random-subspace ensemble anomaly detector that trains multiple ZScoreDetector instances on random channel subsets and aggregates their binary predictions via strict-majority voting into a unified per-sample anomaly decision."""
    n_estimators: int
    subspace_fraction: float
    threshold: float
    rolling_window: int
    subspaces: list[np.ndarray]
    sub_detectors: list[ZScoreDetector]

    def __init__(self, n_estimators: int=N_ESTIMATORS, subspace_fraction: float=SUBSPACE_FRACTION, threshold: float=Z_SCORE_THRESHOLD, rolling_window: int=ROLLING_WINDOW):
        """Stores configuration parameters as public attributes and creates an internal RNG for reproducible subspace selection."""
        self.n_estimators = n_estimators
        self.subspace_fraction = subspace_fraction
        self.threshold = threshold
        self.rolling_window = rolling_window
        self.subspaces = []
        self.sub_detectors = []
        self._rng = np.random.default_rng(42)
        self._is_fitted = False

    def fit(self, signal: np.ndarray) -> None:
        """Trains the ensemble on signal, a 2-D numpy array of shape (n_channels, n_samples)."""
        if signal.size == 0:
            raise ValueError('signal must not be empty')
        n_channels = signal.shape[0]
        n_sub_channels = max(1, int(n_channels * self.subspace_fraction))
        self.subspaces = []
        self.sub_detectors = []
        for _ in range(self.n_estimators):
            if n_sub_channels >= n_channels:
                current_indices = np.arange(n_channels)
            else:
                current_indices = np.sort(self._rng.choice(n_channels, size=n_sub_channels, replace=False))
            self.subspaces.append(current_indices)
            detector = ZScoreDetector(threshold=self.threshold, rolling_window=self.rolling_window)
            sub_signal = signal[current_indices, :]
            detector.fit(sub_signal)
            self.sub_detectors.append(detector)
        self._is_fitted = True

    def predict(self, signal: np.ndarray) -> list[int]:
        """Returns a binary anomaly label list of length n_samples."""
        if not self._is_fitted:
            raise RuntimeError('Must call fit before predict')
        n_samples = signal.shape[1]
        votes = np.zeros(n_samples, dtype=int)
        for i, indices in enumerate(self.subspaces):
            sub_signal = signal[indices, :]
            sub_predictions = self.sub_detectors[i].predict(sub_signal)
            votes += np.array(sub_predictions)
        labels = [1 if v > self.n_estimators / 2 else 0 for v in votes]
        return labels

    def scores(self, signal: np.ndarray) -> list[float]:
        """Returns the overall maximum absolute Z-score across all subspaces and channels for each sample position."""
        if not self._is_fitted:
            raise RuntimeError('Must call fit before scores')
        n_samples = signal.shape[1]
        result: list[float] = []
        for t in range(n_samples):
            max_score = 0.0
            for indices in self.subspaces:
                sub_signal = signal[indices, :]
                for ch_offset in range(len(indices)):
                    window = sub_signal[ch_offset, max(0, t - self.rolling_window + 1):t + 1]
                    mean = float(np.mean(window))
                    std = float(np.std(window))
                    if std > 0.0:
                        z = abs(float(sub_signal[ch_offset, t] - mean) / std)
                        if z > max_score:
                            max_score = z
            result.append(max_score)
        return result
