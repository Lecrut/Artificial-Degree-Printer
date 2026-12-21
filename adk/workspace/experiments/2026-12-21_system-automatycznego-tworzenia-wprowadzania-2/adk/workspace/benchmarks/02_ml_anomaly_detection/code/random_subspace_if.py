"""Implements the proposed anomaly detector: an ensemble of Isolation Forest detectors each trained on a random subspace of channels, with averaged anomaly scoring."""
import numpy as np
from sklearn.ensemble import IsolationForest

class RandomSubspaceIF:
    """An ensemble of Isolation Forest detectors, each trained on a random subspace of feature channels, with anomaly scores computed as the mean negated score across all subspace detectors so that higher values indicate stronger anomaly evidence."""
    n_subspaces: int
    subspace_fraction: float
    n_estimators: int
    contamination: float
    random_state: int

    def __init__(self, n_subspaces: int, subspace_fraction: float, n_estimators: int, contamination: float, random_state: int) -> None:
        """Initializes the ensemble with the specified hyperparameters.

        Args:
            n_subspaces: Number of random subspace detectors in the ensemble.
            subspace_fraction: Proportion of channels each subspace detector sees, in (0, 1].
            n_estimators: Number of trees in each individual Isolation Forest.
            contamination: Expected proportion of anomalies passed to each Isolation Forest.
            random_state: Integer seed for reproducibility.
        """
        self.n_subspaces = n_subspaces
        self.subspace_fraction = subspace_fraction
        self.n_estimators = n_estimators
        self.contamination = contamination
        self.random_state = random_state
        self._models: list[IsolationForest] = []
        self._subspace_indices: list[np.ndarray] = []
        self._n_channels: int = 0
        self._fitted: bool = False

    def fit(self, train_data: np.ndarray) -> None:
        """Trains all subspace detectors.

        Args:
            train_data: 2D array of shape (n_samples, n_channels) with normal training data.

        Raises:
            ValueError: If train_data is not 2D or has fewer samples than n_estimators.
        """
        if train_data.ndim != 2:
            raise ValueError(f'train_data must be a 2D array, got {train_data.ndim}D')
        n_samples, n_channels = train_data.shape
        if n_samples < self.n_estimators:
            raise ValueError(f'train_data has {n_samples} samples, which is fewer than n_estimators={self.n_estimators}')
        rng = np.random.RandomState(self.random_state)
        n_subspace_channels = max(1, int(n_channels * self.subspace_fraction))
        self._models = []
        self._subspace_indices = []
        for _ in range(self.n_subspaces):
            indices = rng.choice(n_channels, size=n_subspace_channels, replace=False)
            indices.sort()
            model = IsolationForest(n_estimators=self.n_estimators, contamination=self.contamination, random_state=rng.randint(0, 2 ** 31 - 1))
            model.fit(train_data[:, indices])
            self._models.append(model)
            self._subspace_indices.append(indices)
        self._n_channels = n_channels
        self._fitted = True

    def score(self, test_data: np.ndarray) -> list[float]:
        """Computes anomaly scores for each sample in test_data.

        Args:
            test_data: 2D array of shape (n_samples, n_channels).

        Returns:
            List of float anomaly scores where higher values indicate stronger anomaly evidence.

        Raises:
            RuntimeError: If fit has not been called.
            ValueError: If test_data is not 2D or has an unexpected number of columns.
        """
        if not self._fitted:
            raise RuntimeError('fit has not been called yet')
        if test_data.ndim != 2:
            raise ValueError(f'test_data must be a 2D array, got {test_data.ndim}D')
        if test_data.shape[1] != self._n_channels:
            raise ValueError(f'test_data has {test_data.shape[1]} columns, but expected {self._n_channels} channels from fit')
        if test_data.shape[0] == 0:
            return []
        all_scores = np.zeros((len(self._models), test_data.shape[0]))
        for i, (model, indices) in enumerate(zip(self._models, self._subspace_indices)):
            all_scores[i] = model.score_samples(test_data[:, indices])
        return list(-np.mean(all_scores, axis=0))

    def predict(self, test_data: np.ndarray, threshold: float) -> list[int]:
        """Produces binary anomaly labels by comparing anomaly scores to a given threshold.

        Args:
            test_data: 2D array of shape (n_samples, n_channels).
            threshold: Float threshold; samples with score >= threshold are anomalous.

        Returns:
            List of 1 for anomalous samples (score >= threshold) and
            0 for normal samples (score < threshold).

        Raises:
            RuntimeError: If fit has not been called.
        """
        if not self._fitted:
            raise RuntimeError('fit has not been called yet')
        if test_data.shape[0] == 0:
            return []
        scores = self.score(test_data)
        return [1 if s >= threshold else 0 for s in scores]
