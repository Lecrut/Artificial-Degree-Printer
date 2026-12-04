"""Implements a robust anomaly detector using an ensemble of detectors, each operating on a randomly selected subset of feature channels."""
import numpy as np
from academic_blueprint.parameters import N_ENSEMBLE_MEMBERS, SUBSPACE_RATIO, Z_THRESHOLD, ENSEMBLE_THRESHOLD

class RandomSubspaceEnsemble:
    """An ensemble of Z-score detectors, each trained on a random subset of the input features."""
    n_members: int
    subspace_ratio: float
    z_threshold: float
    ensemble_threshold: int
    _seed: int

    def __init__(self, n_members: int=N_ENSEMBLE_MEMBERS, subspace_ratio: float=SUBSPACE_RATIO, z_threshold: float=Z_THRESHOLD, ensemble_threshold: int=ENSEMBLE_THRESHOLD, seed: int=0) -> None:
        """Initializes the ensemble with the specified hyperparameters and a random seed. The seed ensures reproducible subspace selection across instances."""
        self.n_members: int = n_members
        self.subspace_ratio: float = subspace_ratio
        self.z_threshold: float = z_threshold
        self.ensemble_threshold: int = ensemble_threshold
        self._seed: int = seed
        self._rng: np.random.Generator = np.random.default_rng(seed)
        self._subspaces: list[list[int]] = []
        self._means: list[np.ndarray] = []
        self._stds: list[np.ndarray] = []
        self._fitted: bool = False

    def fit(self, data: list) -> None:
        """Fits the ensemble to the data by selecting random subspaces for each member and computing the mean and standard deviation for those features. data must be a list of samples where each sample is a sequence of feature values. This method is required to compute statistics for prediction."""
        arr: np.ndarray = np.asarray(data, dtype=float)
        n_features: int = arr.shape[1]
        n_selected: int = max(1, int(round(n_features * self.subspace_ratio)))
        all_indices: list[int] = list(range(n_features))
        self._subspaces: list[list[int]] = []
        self._means: list[np.ndarray] = []
        self._stds: list[np.ndarray] = []
        for _ in range(self.n_members):
            selected_indices: list[int] = self._rng.choice(all_indices, size=n_selected, replace=False).tolist()
            self._subspaces.append(selected_indices)
            features: np.ndarray = arr[:, selected_indices]
            means: np.ndarray = np.mean(features, axis=0)
            stds: np.ndarray = np.std(features, axis=0)
            stds: np.ndarray = np.where(stds == 0.0, 1.0, stds)
            self._means.append(means)
            self._stds.append(stds)
        self._fitted: bool = True

    def predict(self, data: list) -> list:
        """Predicts anomaly scores for the given data. Returns a list of integers (0 or 1) of the same length as data, where 1 indicates an anomaly. A sample is predicted as an anomaly if the number of ensemble members flagging it as anomalous exceeds ensemble_threshold."""
        if not self._fitted:
            raise ValueError('Model must be fit before predicting.')
        arr: np.ndarray = np.asarray(data, dtype=float)
        n_samples: int = arr.shape[0]
        vote_counts: np.ndarray = np.zeros(n_samples, dtype=int)
        for i in range(self.n_members):
            selected_indices: list[int] = self._subspaces[i]
            features: np.ndarray = arr[:, selected_indices]
            means: np.ndarray = self._means[i]
            stds: np.ndarray = self._stds[i]
            z_scores: np.ndarray = np.abs((features - means) / stds)
            member_anomalies: np.ndarray = np.any(z_scores > self.z_threshold, axis=1).astype(int)
            vote_counts += member_anomalies
        predictions: list[int] = (vote_counts > self.ensemble_threshold).astype(int).tolist()
        return predictions
