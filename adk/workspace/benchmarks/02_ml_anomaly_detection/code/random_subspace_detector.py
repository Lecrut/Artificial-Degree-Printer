"""Implement the proposed anomaly detector: an ensemble of IsolationForest models each trained on a random subspace of channels, with configurable aggregation strategy."""
import numpy as np
from sklearn.ensemble import IsolationForest
from parameters import N_CHANNELS, N_SUBSPACES, SUBSPACE_FRACTION, ISOLATION_N_ESTIMATORS, RANDOM_SEED_BASE, Z_THRESHOLD, SIGNAL_LENGTH
_DEFAULT_SEED_OFFSET: int = 0
_DEFAULT_CONTAMINATION: float = 0.1
_AGGREGATION_MAJORITY: str = 'majority'
_AGGREGATION_MEAN: str = 'mean'

class RandomSubspaceDetector:
    """Ensemble detector that trains multiple IsolationForest models on random channel subspaces and aggregates their predictions to detect anomalies in multi-channel telemetry data."""
    n_subspaces: int
    subspace_fraction: float
    aggregation: str

    def __init__(self, n_subspaces: int=N_SUBSPACES, subspace_fraction: float=SUBSPACE_FRACTION, aggregation: str=_AGGREGATION_MAJORITY, seed: int=RANDOM_SEED_BASE) -> None:
        """Initialize the detector with the given number of subspaces, fraction of channels per subspace, aggregation strategy, and RNG seed."""
        if n_subspaces < 1:
            raise ValueError(f'n_subspaces must be >= 1, got {n_subspaces}')
        if not 0.0 < subspace_fraction <= 1.0:
            raise ValueError(f'subspace_fraction must be in (0, 1], got {subspace_fraction}')
        if aggregation not in (_AGGREGATION_MAJORITY, _AGGREGATION_MEAN):
            raise ValueError(f"aggregation must be '{_AGGREGATION_MAJORITY}' or '{_AGGREGATION_MEAN}', got '{aggregation}'")
        self.n_subspaces = n_subspaces
        self.subspace_fraction = subspace_fraction
        self.aggregation = aggregation
        self._seed = seed

    def detect(self, data: np.ndarray, threshold: float=Z_THRESHOLD, contamination: float=_DEFAULT_CONTAMINATION) -> list[int]:
        """Return a list of length SIGNAL_LENGTH with binary anomaly labels (1 = anomalous, 0 = normal) for each time point."""
        n_samples = data.shape[0]
        n_channels = N_CHANNELS
        n_features_per_subspace = max(1, round(self.subspace_fraction * n_channels))
        rng = np.random.RandomState(self._seed + _DEFAULT_SEED_OFFSET)
        if self.aggregation == _AGGREGATION_MAJORITY:
            votes = np.zeros(n_samples, dtype=np.int64)
        else:
            accumulated_scores = np.zeros(n_samples, dtype=np.float64)
        for i in range(self.n_subspaces):
            channel_indices = rng.choice(n_channels, size=n_features_per_subspace, replace=False)
            channel_indices.sort()
            subspace_data = data[:, channel_indices]
            forest = IsolationForest(n_estimators=ISOLATION_N_ESTIMATORS, contamination=contamination, random_state=self._seed + _DEFAULT_SEED_OFFSET + i)
            forest.fit(subspace_data)
            if self.aggregation == _AGGREGATION_MAJORITY:
                labels = forest.predict(subspace_data)
                votes += (labels == -1).astype(np.int64)
            else:
                raw_scores = -forest.score_samples(subspace_data)
                accumulated_scores += raw_scores
        if self.aggregation == _AGGREGATION_MAJORITY:
            majority_threshold = self.n_subspaces // 2
            result = (votes > majority_threshold).astype(int)
        else:
            mean_scores = accumulated_scores / self.n_subspaces
            result = (mean_scores > threshold).astype(int)
        return result.tolist()

    def score(self, data: np.ndarray, contamination: float=_DEFAULT_CONTAMINATION) -> list[float]:
        """Return a list of length SIGNAL_LENGTH with continuous anomaly scores for each time point."""
        n_samples = data.shape[0]
        n_channels = N_CHANNELS
        n_features_per_subspace = max(1, round(self.subspace_fraction * n_channels))
        rng = np.random.RandomState(self._seed + _DEFAULT_SEED_OFFSET)
        accumulated_scores = np.zeros(n_samples, dtype=np.float64)
        for i in range(self.n_subspaces):
            channel_indices = rng.choice(n_channels, size=n_features_per_subspace, replace=False)
            channel_indices.sort()
            subspace_data = data[:, channel_indices]
            forest = IsolationForest(n_estimators=ISOLATION_N_ESTIMATORS, contamination=contamination, random_state=self._seed + _DEFAULT_SEED_OFFSET + i)
            forest.fit(subspace_data)
            raw_scores = -forest.score_samples(subspace_data)
            accumulated_scores += raw_scores
        mean_scores = accumulated_scores / self.n_subspaces
        return mean_scores.tolist()
