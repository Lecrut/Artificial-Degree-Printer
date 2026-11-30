"""Implements a robust anomaly detection ensemble using detectors operating on random feature subspaces."""
import numpy as np
from research_parameters import N_ENSEMBLE_MEMBERS, SUBSPACE_FRACTION, Z_THRESHOLD

class RandomSubspaceDetector:
    """An ensemble detector that selects random subsets of features to improve robustness."""
    n_members: int
    subspace_size: int
    seed: int

    def __init__(self, seed: int) -> None:
        """Initializes the ensemble detector with the given random seed."""
        self.seed = seed
        self.n_members = N_ENSEMBLE_MEMBERS
        self.subspace_size = 0
        self._rng = np.random.default_rng(seed)

    def detect(self, data: list) -> list:
        """Detects anomalies in the input data.

    Returns a list of booleans, where each element corresponds to a sample in the input,
    indicating whether it is flagged as an anomaly (True) or normal (False). The input
    is expected to be a list of rows (samples), where each row is a list of numeric feature values.
    """
        if not data:
            return []
        arr = np.asarray(data, dtype=float)
        if arr.ndim == 1:
            n_samples, n_features = (arr.shape[0], 1)
        else:
            n_samples, n_features = arr.shape
        self.subspace_size = max(1, int(n_features * SUBSPACE_FRACTION))
        anomaly_scores = np.zeros(n_samples, dtype=float)
        for _ in range(self.n_members):
            feature_indices = self._rng.choice(n_features, size=self.subspace_size, replace=False)
            subdata = arr[:, feature_indices]
            mean = subdata.mean(axis=0)
            std = subdata.std(axis=0)
            std[std == 0] = 1.0
            z_scores = np.abs((subdata - mean) / std)
            member_scores = np.max(z_scores, axis=1)
            anomaly_scores += member_scores
        anomaly_scores /= self.n_members
        is_anomaly = anomaly_scores > Z_THRESHOLD
        return is_anomaly.tolist()
