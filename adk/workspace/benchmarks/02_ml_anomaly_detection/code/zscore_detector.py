"""Implements a static, univariate baseline anomaly detector based on Z-scores."""
import numpy as np
from research_parameters import Z_THRESHOLD

class ZscoreDetector:
    """A static anomaly detector that flags samples as anomalous if their Z-score exceeds a fixed threshold."""
    threshold: float

    def __init__(self, threshold: float=Z_THRESHOLD) -> None:
        """Initializes the detector with the Z-score threshold used for classification."""
        self.threshold: float = threshold

    def detect(self, data: list) -> list:
        """Detects anomalies in the input data. Returns a list of booleans of the same length as the input, where True indicates an anomaly. The Z-score for each element is computed against the global mean and standard deviation of the dataset (using population standard deviation). Elements with a standard deviation of zero are treated as non-anomalous."""
        arr: np.ndarray = np.asarray(data, dtype=float)
        mean: float = float(np.mean(arr))
        std: float = float(np.std(arr))
        if std == 0.0:
            return [False] * len(arr)
        z_scores: np.ndarray = (arr - mean) / std
        return [bool(abs(z) > self.threshold) for z in z_scores]
