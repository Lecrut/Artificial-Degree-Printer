"""Implements the static univariate Z-score anomaly detector used as the baseline method."""
import numpy as np

class ZScoreDetector:
    """A static univariate Z-score anomaly detector. It learns per-channel mean and standard deviation from training data and returns continuous absolute Z-scores for test data, allowing the evaluation module to determine anomalies based on fixed thresholds."""
    means_: np.ndarray
    stds_: np.ndarray
    threshold: float

    def __init__(self, threshold: float) -> None:
        """Initializes the detector with a Z-score threshold provided by the caller. Stores `threshold` for potential internal logic or default labeling if required."""
        self.threshold = threshold

    def fit(self, X_train: np.ndarray) -> None:
        """Computes the per-channel mean and standard deviation from `X_train`. Stores them as `means_` and `stds_` attributes. If a channel has zero variance in the training set, its standard deviation is set to 1.0 to avoid division by zero during prediction."""
        self.means_ = np.mean(X_train, axis=0)
        raw_stds = np.std(X_train, axis=0, ddof=0)
        self.stds_ = np.where(raw_stds == 0.0, 1.0, raw_stds)

    def predict_scores(self, X_test: np.ndarray) -> np.ndarray:
        """Computes and returns a 2D array of continuous Z-scores with shape `(n_samples, n_channels)`. Each element is the absolute deviation of the input sample from the fitted mean for that channel, normalized by the fitted standard deviation. Higher values indicate higher anomaly likelihood in that specific channel."""
        return np.abs(X_test - self.means_) / self.stds_
