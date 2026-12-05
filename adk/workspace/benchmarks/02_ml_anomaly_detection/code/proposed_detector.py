"""Implements a Random Subspace Ensemble anomaly detector for multi-channel physiological time series data."""
import numpy as np
from parameters import FEATURE_FRACTION, N_ENSEMBLE_MEMBERS, Z_THRESHOLD

MAJORITY_FRACTION: float = 0.5

class RandomSubspaceEnsemble:
    """An ensemble of anomaly detectors operating on random feature subspaces."""
    n_members: int
    feature_fraction: float

    def __init__(self, n_members: int=N_ENSEMBLE_MEMBERS, feature_fraction: float=FEATURE_FRACTION) -> None:
        """Initializes the ensemble with the specified number of members and fraction of features to use in each subspace."""
        self.n_members: int = n_members
        self.feature_fraction: float = feature_fraction
        self._member_indices: list[np.ndarray] = []
        self._member_means: list[np.ndarray] = []
        self._member_std: list[np.ndarray] = []
        self._n_features: int = 0
        self._fitted: bool = False

    def fit(self, data: np.ndarray) -> None:
        """Fits the ensemble models to the provided training data. Expects a 2D array of shape (n_samples, n_channels). Stores the learned parameters for each member detector."""
        self._n_features = data.shape[1]
        n_features_per_member = max(1, int(self._n_features * self.feature_fraction))
        self._member_indices = []
        self._member_means = []
        self._member_std = []
        self._fitted = True
        
        for _ in range(self.n_members):
            indices = np.random.choice(self._n_features, size=n_features_per_member, replace=False)
            self._member_indices.append(indices)
            
            member_data = data[:, indices]
            
            means = np.mean(member_data, axis=0)
            stds = np.std(member_data, axis=0)
            
            stds = np.where(stds == 0.0, 1.0, stds)
            
            self._member_means.append(means)
            self._member_std.append(stds)

    def detect(self, data: np.ndarray) -> list[bool]:
        """Detects anomalies in the input data. Expects a 2D array of shape (n_samples, n_channels). Returns a list of booleans, where True indicates an anomaly. The result is a consensus of the individual member detectors."""
        n_samples = data.shape[0]
        votes = np.zeros(n_samples, dtype=int)
        
        for i in range(self.n_members):
            indices = self._member_indices[i]
            member_data = data[:, indices]
            
            z_scores = np.abs((member_data - self._member_means[i]) / self._member_std[i])
            
            max_z_scores = np.max(z_scores, axis=1)
            member_flags = max_z_scores > Z_THRESHOLD
            
            votes += member_flags.astype(int)
        
        threshold_votes = int(self.n_members * MAJORITY_FRACTION)
        final_flags = votes >= threshold_votes
        
        return final_flags.tolist()
