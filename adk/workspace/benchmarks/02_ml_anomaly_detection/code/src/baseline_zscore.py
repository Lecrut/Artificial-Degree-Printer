"""Implements the static univariate Z-score anomaly detector as the baseline."""

import numpy as np
from academic_blueprint.parameters import Z_THRESHOLD


class ZScoreDetector:
    """Static anomaly detector using univariate Z-score on multi-channel physiological data."""

    threshold: float

    def __init__(self, threshold: float = Z_THRESHOLD) -> None:
        """Initializes the detector with the Z-score threshold used for anomaly classification."""
        self.threshold = threshold

    def predict(self, data: list) -> list:
        """Predicts anomaly labels for the input data matrix. Returns a list of integers (0 for normal, 1 for anomaly) with length equal to the number of samples. A sample is marked as an anomaly if the absolute Z-score of any of its channels exceeds the threshold."""
        arr: np.ndarray = np.asarray(data, dtype=np.float64)
        means: np.ndarray = np.mean(arr, axis=0)
        stds: np.ndarray = np.std(arr, axis=0)
        safe_stds: np.ndarray = np.where(stds == 0, 1, stds)
        z_scores: np.ndarray = (arr - means) / safe_stds
        absolute_z: np.ndarray = np.abs(z_scores)
        is_anomaly: np.ndarray = np.any(absolute_z > self.threshold, axis=1)
        return [int(flag) for flag in is_anomaly]
