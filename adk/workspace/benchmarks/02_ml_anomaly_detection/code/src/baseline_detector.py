"""Provides a static univariate Z-score anomaly detector for baseline comparison."""
import numpy as np
from src.parameters import Z_THRESHOLD

STD_EPSILON: float = 1e-8

class ZScoreDetector:
    """A univariate anomaly detector that computes Z-scores for each feature channel independently and flags anomalies where the absolute Z-score exceeds a threshold."""
    means: np.ndarray
    stds: np.ndarray

    def fit(self, data: np.ndarray) -> None:
        """Computes the mean and standard deviation for each feature channel in the provided data. The data is expected to be a 2D array of shape (n_samples, n_features). Updates the internal means and stds attributes to reflect the statistics of the training data. If the standard deviation of a channel is zero, it is set to a small epsilon to avoid division by zero."""
        self.means = np.mean(data, axis=0)
        self.stds = np.std(data, axis=0)
        self.stds = np.where(self.stds < STD_EPSILON, STD_EPSILON, self.stds)

    def predict(self, data: np.ndarray) -> list[int]:
        """Predicts anomaly labels for the given data. The data is expected to be a 2D array of shape (n_samples, n_features). Returns a list of integers (0 for normal, 1 for anomaly) of length n_samples. A sample is predicted as anomalous if the absolute Z-score of any of its feature channels exceeds the Z_THRESHOLD constant. The Z-score is calculated as (x - mean) / std for each feature."""
        z_scores = (data - self.means) / self.stds
        abs_z = np.abs(z_scores)
        is_anomaly = np.any(abs_z > Z_THRESHOLD, axis=1)
        return is_anomaly.astype(int).tolist()
