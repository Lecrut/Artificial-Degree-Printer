"""Implements the Random Subspace Ensemble anomaly detector that aggregates detections across random feature subspaces using Isolation Forest base learners."""
from parameters import N_ESTIMATORS_SUBSPACE, SUBSPACE_DIM, FOREST_CONTAMINATION, RANDOM_SEED_BASE
from sklearn.ensemble import IsolationForest
import numpy as np

class RandomSubspaceDetector:
    """Random Subspace Ensemble anomaly detector that fits Isolation Forest models on random feature subspaces and aggregates their anomaly scores for multi-channel physiological telemetry."""
    n_estimators: int = N_ESTIMATORS_SUBSPACE
    subspace_dim: int = SUBSPACE_DIM
    contamination: float = FOREST_CONTAMINATION

    def __init__(self, n_estimators: int=N_ESTIMATORS_SUBSPACE, subspace_dim: int=SUBSPACE_DIM, contamination: float=FOREST_CONTAMINATION, seed: int=RANDOM_SEED_BASE) -> None:
        """Initialize the detector with hyperparameters. n_estimators controls the total number of subspace estimators to build, subspace_dim is the number of channels selected for each estimator's random subspace, contamination is the expected proportion of anomalies passed to Isolation Forest, and seed determines reproducibility of subspace selection and model fitting. Two calls with the same seed produce identical models. Attributes n_estimators, subspace_dim, contamination are stored as-is for external inspection."""
        self.n_estimators = n_estimators
        self.subspace_dim = subspace_dim
        self.contamination = contamination
        self._seed = seed
        self._fitted = False

    def fit(self, signals: np.ndarray) -> None:
        """Fit the ensemble to training data. signals must be a 2-D numpy array of shape (n_samples, n_channels) with channels along axis 1; the caller produces this via np.stack(channel_arrays, axis=1) from the per-channel list returned by data_generator. A 1-D array raises ValueError. The method randomly selects n_estimators feature subspaces (each of dimension subspace_dim) from the channel dimension, fits one Isolation Forest per subspace on the corresponding channel columns, and stores all fitted estimators internally. If the number of channels in the input is less than subspace_dim, each subspace uses all available channels. Does not return anything. Must be called before compute_scores or predict."""
        signals = np.asarray(signals, dtype=np.float64)
        if signals.ndim == 3 and signals.shape[0] == 1:
            signals = signals[0]
        if signals.ndim == 1:
            raise ValueError('signals must be a 2-D array of shape (n_samples, n_channels)')
        if signals.ndim != 2:
            raise ValueError('signals must be a 2-D array of shape (n_samples, n_channels)')
        n_channels = signals.shape[1]
        effective_dim = min(self.subspace_dim, n_channels)
        rng = np.random.RandomState(self._seed)
        self._subspaces: list[np.ndarray] = []
        self._models: list[IsolationForest] = []
        for _ in range(self.n_estimators):
            cols = rng.choice(n_channels, size=effective_dim, replace=False)
            self._subspaces.append(cols)
            model = IsolationForest(n_estimators=N_ESTIMATORS_SUBSPACE, contamination=self.contamination, random_state=rng.randint(0, 2 ** 31 - 1))
            model.fit(signals[:, cols])
            self._models.append(model)
        self._fitted = True

    def compute_scores(self, signals: np.ndarray) -> list[np.ndarray]:
        """Compute aggregated anomaly scores for each sample in the input signal. signals must be a 2-D numpy array of shape (n_samples, n_channels) with channels along axis 1. A 1-D array raises ValueError. Every fitted subspace Isolation Forest scores the corresponding channel subset; scores from all subspaces are combined by taking the maximum negative score (higher means more anomalous). Returns a list containing a single numpy array of shape (n_samples,) with the aggregated anomaly score for every sample. Scores are unbounded floats where higher values indicate greater anomaly likelihood. Must be called after fit; raises RuntimeError if fit has not been called."""
        if not self._fitted:
            raise RuntimeError('fit must be called before compute_scores')
        signals = np.asarray(signals, dtype=np.float64)
        if signals.ndim == 3 and signals.shape[0] == 1:
            signals = signals[0]
        if signals.ndim != 2:
            raise ValueError('signals must be a 2-D array of shape (n_samples, n_channels)')
        n_samples = signals.shape[0]
        aggregated = np.full(n_samples, -np.inf)
        for cols, model in zip(self._subspaces, self._models):
            raw = model.score_samples(signals[:, cols])
            neg = -raw
            aggregated = np.maximum(aggregated, neg)
        return [aggregated]

    def predict(self, signals: np.ndarray, threshold: float) -> list[np.ndarray]:
        """Predict binary anomaly labels for each sample.

    Internally calls compute_scores, then labels each sample as
    anomalous (1) if its score exceeds threshold, or normal (0)
    otherwise.

    Args:
        signals: 2-D array of shape (n_samples, n_channels).
        threshold: float applied to the aggregated score scale.

    Returns:
        List containing a single integer array of 0/1 values of
        shape (n_samples,).

    Raises:
        RuntimeError: if fit has not been called.
        ValueError: if signals is not 2-D.
    """
        if not self._fitted:
            raise RuntimeError('fit must be called before predict')
        signals = np.asarray(signals, dtype=np.float64)
        if signals.ndim == 3 and signals.shape[0] == 1:
            signals = signals[0]
        if signals.ndim != 2:
            raise ValueError('signals must be a 2-D array of shape (n_samples, n_channels)')
        scores_list = self.compute_scores(signals)
        scores = scores_list[0]
        labels = (scores > threshold).astype(int)
        return [labels]
