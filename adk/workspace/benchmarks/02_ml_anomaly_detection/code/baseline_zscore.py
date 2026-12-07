"""Implements a baseline static anomaly detector based on multi-dimensional Z-score values."""
import numpy as np
from research_parameters import Z_THRESHOLD

class ZScoreDetector:
    """A baseline anomaly detector that computes the Z-score for each sample across all features."""

    def fit(self, X: np.ndarray) -> None:
        """Computes the mean and standard deviation for each feature in the dataset X. Updates the internal statistics used for Z-score calculation. X is expected to be a 2D array of shape (n_samples, n_features)."""
        self._mean: np.ndarray = np.mean(X, axis=0)
        self._std: np.ndarray = np.std(X, axis=0)
        self._std[self._std == 0.0] = 1.0

    def predict_proba(self, X: np.ndarray) -> list[float]:
        """Predicts anomaly scores for the samples in X. For each sample, it computes the Z-score magnitude as the Euclidean norm of the standardized features. Returns a list of floats where each score indicates the anomaly level; higher values indicate higher likelihood of anomaly. Assumes fit() has been called previously."""
        standardized = (X - self._mean) / self._std
        scores = np.linalg.norm(standardized, axis=1)
        return scores.tolist()
