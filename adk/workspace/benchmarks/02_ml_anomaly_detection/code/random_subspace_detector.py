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

    def __init__(self, n_subspaces: int=N_SUBSPACES, subspace_fraction: float=SUBSPACE_FRACTION, aggregation: str=_AGGREGATION_MAJORITY) -> None:
        """Initialize the detector with the given number of subspaces, fraction of channels per subspace, and aggregation strategy."""
        if n_subspaces < 1:
            raise ValueError(f'n_subspaces must be >= 1, got {n_subspaces}')
        if not 0.0 < subspace_fraction <= 1.0:
            raise ValueError(f'subspace_fraction must be in (0, 1], got {subspace_fraction}')
        if aggregation not in (_AGGREGATION_MAJORITY, _AGGREGATION_MEAN):
            raise ValueError(f"aggregation must be '{_AGGREGATION_MAJORITY}' or '{_AGGREGATION_MEAN}', got '{aggregation}'")
        self.n_subspaces = n_subspaces
        self.subspace_fraction = subspace_fraction
        self.aggregation = aggregation

    def detect(self, data: np.ndarray, threshold: float=Z_THRESHOLD) -> list[int]:
        """Return a list of length SIGNAL_LENGTH with binary anomaly labels (1 = anomalous, 0 = normal) for each time point. `data` has shape (SIGNAL_LENGTH, N_CHANNELS). Each subspace is formed by randomly selecting `round(subspace_fraction * N_CHANNELS)` channels (at least 1) without replacement; an IsolationForest (n_estimators=ISOLATION_N_ESTIMATORS, contamination=CONTAMINATION_RATIOS[0]) is fit on that subspace and produces per-sample anomaly scores or labels. For 'majority' aggregation, each subspace votes (1 or 0 per sample after threshold comparison) and the final label is 1 if strictly more than n_subspaces // 2 subspace votes are 1. For 'mean' aggregation, the raw anomaly scores from each subspace are averaged and a sample is flagged as 1 if the averaged score exceeds `threshold`. The `threshold` parameter is used only with 'mean' aggregation (default Z_THRESHOLD = 3.0). Returns a plain Python list of ints of length SIGNAL_LENGTH. Deterministic for a given data array and detector state (same seed derivation)."""
        from parameters import CONTAMINATION_RATIOS
        contamination = CONTAMINATION_RATIOS[0] if isinstance(CONTAMINATION_RATIOS, list) else _DEFAULT_CONTAMINATION
        n_samples = data.shape[0]
        n_channels = N_CHANNELS
        n_features_per_subspace = max(1, round(self.subspace_fraction * n_channels))
        rng = np.random.RandomState(RANDOM_SEED_BASE + _DEFAULT_SEED_OFFSET)
        if self.aggregation == _AGGREGATION_MAJORITY:
            votes = np.zeros(n_samples, dtype=np.int64)
        else:
            accumulated_scores = np.zeros(n_samples, dtype=np.float64)
        for i in range(self.n_subspaces):
            channel_indices = rng.choice(n_channels, size=n_features_per_subspace, replace=False)
            channel_indices.sort()
            subspace_data = data[:, channel_indices]
            forest = IsolationForest(n_estimators=ISOLATION_N_ESTIMATORS, contamination=contamination, random_state=RANDOM_SEED_BASE + _DEFAULT_SEED_OFFSET + i)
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

    def score(self, data: np.ndarray) -> list[float]:
        """Return a list of length SIGNAL_LENGTH with continuous anomaly scores for each time point. `data` has shape (SIGNAL_LENGTH, N_CHANNELS). Scores are computed the same way as in `detect`: each subspace's IsolationForest produces raw anomaly scores (higher = more anomalous), and the final score per time point is the mean across all subspaces (always mean-based for score output, regardless of the aggregation strategy set at init). The returned values are floats in an unbounded range where higher values indicate stronger anomaly evidence. Returns a plain Python list of floats of length SIGNAL_LENGTH. Deterministic for a given data array and detector state."""
        from parameters import CONTAMINATION_RATIOS
        contamination = CONTAMINATION_RATIOS[0] if isinstance(CONTAMINATION_RATIOS, list) else 0.1
        n_samples = data.shape[0]
        n_channels = N_CHANNELS
        n_features_per_subspace = max(1, round(self.subspace_fraction * n_channels))
        rng = np.random.RandomState(RANDOM_SEED_BASE + _DEFAULT_SEED_OFFSET)
        accumulated_scores = np.zeros(n_samples, dtype=np.float64)
        for i in range(self.n_subspaces):
            channel_indices = rng.choice(n_channels, size=n_features_per_subspace, replace=False)
            channel_indices.sort()
            subspace_data = data[:, channel_indices]
            forest = IsolationForest(n_estimators=ISOLATION_N_ESTIMATORS, contamination=contamination, random_state=RANDOM_SEED_BASE + _DEFAULT_SEED_OFFSET + i)
            forest.fit(subspace_data)
            raw_scores = -forest.score_samples(subspace_data)
            accumulated_scores += raw_scores
        mean_scores = accumulated_scores / self.n_subspaces
        return mean_scores.tolist()
