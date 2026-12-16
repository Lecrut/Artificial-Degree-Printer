"""Simplified reimplementation of the CRAFTIIF baseline: cross-resolution random-projection features fed into structured Isolation Forests with adaptive threshold calibration."""
import numpy as np
from sklearn.ensemble import IsolationForest

class CRAFTIIFBaseline:
    """Simplified CRAFTIIF baseline that generates cross-resolution random-projection features at multiple temporal resolutions, trains structured Isolation Forest detectors, and aggregates anomaly scores with adaptive threshold calibration."""
    n_projections: int
    n_estimators: int
    contamination: float
    random_state: int

    def __init__(self, n_projections: int, n_estimators: int, contamination: float, random_state: int) -> None:
        """Initializes the CRAFTIIF baseline. n_projections is the number of random projection feature vectors generated per resolution. n_estimators is the number of Isolation Forest trees per structured detector. contamination is the expected proportion of anomalies in training data (float in (0, 0.5)). random_state is the integer seed for reproducible projection matrices and forest construction; the same seed produces identical projections and forests."""
        self.n_projections = n_projections
        self.n_estimators = n_estimators
        self.contamination = contamination
        self.random_state = random_state
        self._fitted: bool = False
        self._channel_mean: np.ndarray = np.empty(0)
        self._channel_std: np.ndarray = np.empty(0)
        self._projection_matrices: list[np.ndarray] = []
        self._forests: list[IsolationForest] = []
        self._threshold: float = 0.0

    def fit(self, train_data: np.ndarray) -> None:
        """Fits the CRAFTIIF model on train_data of shape (n_train, n_channels). Stores channel-wise mean and standard deviation for normalization, generates n_projections random projection vectors per temporal resolution, builds structured Isolation Forests on the projected training features, and computes an adaptive threshold from the distribution of training scores. Must be called before score or predict. train_data is assumed anomaly-free or low-contamination; no ground-truth labels are used."""
        n_train, n_channels = train_data.shape
        self._channel_mean = train_data.mean(axis=0)
        std = train_data.std(axis=0)
        self._channel_std = np.where(std > 1e-12, std, 1.0)
        n_resolutions = min(4, max(1, n_train // 5))
        rng = np.random.RandomState(self.random_state)
        self._projection_matrices = []
        self._resolution_sizes = []
        normalized = (train_data - self._channel_mean) / self._channel_std
        for r in range(n_resolutions):
            n_samples_res = max(3, n_train // 2 ** r)
            stride = max(1, n_train // n_samples_res)
            idx = np.arange(0, n_train, stride)[:n_samples_res]
            if len(idx) < 2:
                continue
            P = rng.randn(n_channels, self.n_projections)
            P /= np.linalg.norm(P, axis=0, keepdims=True)
            self._projection_matrices.append(P)
            self._resolution_sizes.append(len(idx))
            projected = normalized[idx] @ P
            forest = IsolationForest(n_estimators=self.n_estimators, contamination=self.contamination, random_state=self.random_state + r)
            forest.fit(projected)
            self._forests.append(forest)
        self._forests = []
        all_scores = np.empty(0)
        for r, P in enumerate(self._projection_matrices):
            projected = normalized @ P
            if self._resolution_sizes[r] >= 2:
                forest = IsolationForest(n_estimators=self.n_estimators, contamination=self.contamination, random_state=self.random_state + r)
                forest.fit(projected)
                self._forests.append(forest)
                scores_r = -forest.score_samples(projected)
                all_scores = np.concatenate([all_scores, scores_r])
        if all_scores.size > 0:
            threshold_percentile = (1.0 - self.contamination) * 100.0
            self._threshold = float(np.percentile(all_scores, threshold_percentile))
        else:
            self._threshold = 0.0
        self._fitted = True

    def score(self, test_data: np.ndarray) -> list[float]:
        """Returns a list of float anomaly scores for each sample in test_data (shape (n_test, n_channels)), where higher values indicate stronger anomaly evidence. Scores are computed by projecting normalized test data through all resolution-specific random projections, scoring with each structured Isolation Forest, and averaging across all detectors. Raises RuntimeError if fit has not been called. Returns an empty list for empty input."""
        if not self._fitted:
            raise RuntimeError('Model must be fitted before scoring.')
        n_test = test_data.shape[0]
        if n_test == 0:
            return []
        normalized = (test_data - self._channel_mean) / self._channel_std
        per_sample = np.zeros(n_test)
        n_forests = len(self._forests)
        for r, P in enumerate(self._projection_matrices):
            if r < n_forests:
                projected = normalized @ P
                scores_r = -self._forests[r].score_samples(projected)
                per_sample += scores_r
        if n_forests > 0:
            per_sample /= n_forests
        return per_sample.tolist()

    def predict(self, test_data: np.ndarray, threshold: float) -> list[int]:
        """Returns a list of integer binary anomaly labels for each sample in test_data: 1 for anomaly (score >= threshold), 0 for normal (score < threshold). Calls score internally. Raises RuntimeError if fit has not been called. Returns an empty list for empty input."""
        scores = self.score(test_data)
        return [1 if s >= threshold else 0 for s in scores]
