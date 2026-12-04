"""Implements a random subspace ensemble anomaly detector that aggregates Z-score predictions from multiple sub-feature spaces."""
import numpy as np
from src.parameters import ENSEMBLE_QUANTILE
from src.baseline_detector import ZScoreDetector
MAJORITY_DIVISOR: int = 2

class SubspaceEnsemble:
    """An ensemble of ZScoreDetectors, each operating on a different randomly selected subset of features."""
    n_subspaces: int
    subspace_dims: list
    seed: int
    detectors: list

    def __init__(self, n_subspaces: int, subspace_dims: list, seed: int) -> None:
        """Initializes the ensemble with the given number of subspaces, the list of dimensions for each subspace, and a seed for random feature selection."""
        self.n_subspaces: int = n_subspaces
        self.subspace_dims: list = subspace_dims
        self.seed: int = seed
        self.detectors: list[ZScoreDetector] = [ZScoreDetector() for _ in range(n_subspaces)]
        self._indices: list[np.ndarray] = []

    def fit(self, data: np.ndarray) -> None:
        """Trains each subspace detector on its respective feature subset of the input data. The data is a 2D array of shape (n_samples, n_features)."""
        n_features: int = data.shape[1]
        rng: np.random.Generator = np.random.default_rng(self.seed)
        self._indices = []
        for i in range(self.n_subspaces):
            d: int = min(self.subspace_dims[i] if i < len(self.subspace_dims) else self.n_subspaces, n_features)
            indices: np.ndarray = rng.choice(n_features, size=d, replace=False)
            self._indices.append(indices)
            subset_data: np.ndarray = data[:, indices]
            self.detectors[i].fit(subset_data)

    def predict(self, data: np.ndarray) -> list:
        """Returns a list of binary anomaly labels (0 or 1) of length n_samples. A sample is predicted as an anomaly if the proportion of detectors voting 'anomaly' is greater than or equal to ENSEMBLE_QUANTILE."""
        n_samples: int = data.shape[0]
        votes: list[np.ndarray] = []
        for i, detector in enumerate(self.detectors):
            indices: np.ndarray = self._indices[i]
            subset_data: np.ndarray = data[:, indices]
            preds: list = detector.predict(subset_data)
            votes.append(np.asarray(preds, dtype=int))
        if not votes:
            return [0] * n_samples
        vote_matrix: np.ndarray = np.column_stack(votes)
        sum_votes: np.ndarray = vote_matrix.sum(axis=1)
        proportions: np.ndarray = sum_votes / self.n_subspaces
        return [int(p >= ENSEMBLE_QUANTILE) for p in proportions]
