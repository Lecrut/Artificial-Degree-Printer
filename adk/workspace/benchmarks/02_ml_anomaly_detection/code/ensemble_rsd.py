"""Implements the Random Subspace Detector ensemble, aggregating multiple subspace-based detectors."""
import numpy as np
_EPSILON_STD: float = 1e-08

class RSDetector:
    """An ensemble anomaly detector that operates on random subspaces of the feature space."""
    _subspace_dim: int
    _n_estimators: int
    _means_: list[np.ndarray]
    _stds_: list[np.ndarray]
    _indices_: list[np.ndarray]

    def __init__(self, subspace_dim: int, n_estimators: int) -> None:
        """Initializes the detector with specific dimensions and ensemble size. Requires all hyperparameters to be provided explicitly by the caller."""
        self._subspace_dim = subspace_dim
        self._n_estimators = n_estimators
        self._means_ = np.empty(0, dtype=object)
        self._stds_ = np.empty(0, dtype=object)
        self._indices_ = np.empty(0, dtype=object)

    def fit(self, X_train: np.ndarray) -> None:
        """Fits the ensemble by learning statistics for each random subspace. For each of n_estimators, selects a random subspace of size subspace_dim and computes per-feature mean and standard deviation from the training data projected onto that subspace."""
        n_samples, n_features = X_train.shape
        rng = np.random.default_rng()
        self._means_ = np.empty(self._n_estimators, dtype=object)
        self._stds_ = np.empty(self._n_estimators, dtype=object)
        self._indices_ = np.empty(self._n_estimators, dtype=object)
        for i in range(self._n_estimators):
            indices = rng.choice(n_features, size=self._subspace_dim, replace=False)
            X_sub = X_train[:, indices]
            mean = np.mean(X_sub, axis=0)
            std = np.std(X_sub, axis=0, ddof=0)
            std = np.where(std == 0, _EPSILON_STD, std)
            self._means_[i] = mean
            self._stds_[i] = std
            self._indices_[i] = indices

    def predict(self, X_test: np.ndarray) -> np.ndarray:
        """Returns anomaly scores for each sample in X_test. Computes the average normalized distance from the mean across all ensemble members' subspaces. Returns a 1D array of shape (n_samples,) with non-negative float values."""
        n_samples = X_test.shape[0]
        total_scores = np.zeros(n_samples)
        for i in range(self._n_estimators):
            indices = self._indices_[i]
            mean = self._means_[i]
            std = self._stds_[i]
            X_sub = X_test[:, indices]
            scores = np.abs(X_sub - mean) / std
            total_scores += scores.sum(axis=1)
        return total_scores / self._n_estimators

    def predict_scores(self, X_test: np.ndarray) -> np.ndarray:
        """Returns anomaly scores for each sample in X_test. Computes the average normalized distance from the mean across all ensemble members' subspaces. Returns a 1D array of shape (n_samples,) with non-negative float values."""
        if not hasattr(self, '_means_') or len(self._means_) == 0:
            raise AttributeError('predict_scores cannot be called before fit')
        n_samples = X_test.shape[0]
        total_scores = np.zeros(n_samples)
        for i in range(self._n_estimators):
            indices = self._indices_[i]
            mean = self._means_[i]
            std = self._stds_[i]
            X_sub = X_test[:, indices]
            scores = np.abs(X_sub - mean) / std
            total_scores += scores.sum(axis=1)
        return total_scores / self._n_estimators
