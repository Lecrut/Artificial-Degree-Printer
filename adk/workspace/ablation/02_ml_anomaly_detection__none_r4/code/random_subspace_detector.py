"""Implement the proposed random subspace ensemble anomaly detector based on Deep Isolation Forest with random linear representations and deviation-enhanced scoring."""
import numpy as np
from sklearn.ensemble import IsolationForest
from parameters import N_SUBSPACES, N_TREES, SUBSAMPLE_SIZE, DEVIATION_WEIGHT

_COMPOSITE_SCALE: float = 5.0


class RandomSubspaceDetector:
    """Random subspace ensemble anomaly detector implementing Deep Isolation Forest: projects data into random linear subspaces, fits Isolation Forest on each, and scores samples using combined path-length and per-subspace deviation; accepts a seed for full reproducibility of random projections and threshold calibration."""

    n_subspaces: int
    n_trees: int
    subsample_size: int
    deviation_weight: float
    seed: int
    projections: list[np.ndarray]
    models: list[IsolationForest]
    _is_fitted: bool

    def __init__(
        self,
        n_subspaces: int = N_SUBSPACES,
        n_trees: int = N_TREES,
        subsample_size: int = SUBSAMPLE_SIZE,
        deviation_weight: float = DEVIATION_WEIGHT,
        seed: int = 0,
    ) -> None:
        """Initialize the detector with the given hyperparameters."""
        self.n_subspaces = n_subspaces
        self.n_trees = n_trees
        self.subsample_size = subsample_size
        self.deviation_weight = deviation_weight
        self.seed = seed
        self.projections = []
        self.models = []
        self._is_fitted = False
        self._threshold: float = 0.0
        self._dev_min: float = 0.0
        self._dev_max: float = 1.0
        self._score_min: list[float] = []
        self._score_max: list[float] = []

    def _fixed_normalize(self, values: np.ndarray) -> np.ndarray:
        """Normalize deviation values using stored min/max from training data."""
        rng = self._dev_max - self._dev_min
        if rng < 1e-12:
            return np.zeros_like(values)
        return np.clip((values - self._dev_min) / rng, 0.0, 1.0)

    def _normalize_subspace(self, raw: np.ndarray, subspace_idx: int) -> np.ndarray:
        """Normalize raw scores for one subspace using stored training min/max."""
        s_min = self._score_min[subspace_idx]
        s_max = self._score_max[subspace_idx]
        rng = s_max - s_min
        if rng < 1e-12:
            return np.full_like(raw, 1.0)
        return np.clip((raw - s_min) / rng, 0.0, 1.0)

    def fit(self, X: np.ndarray) -> None:
        """Fit the detector on training data. X is a 2-D array of shape (n_samples, n_features)."""
        n_features = X.shape[1]
        self.projections = []
        self.models = []
        rng = np.random.default_rng(self.seed)
        for _ in range(self.n_subspaces):
            if self.subsample_size < n_features:
                basis = _generate_orthonormal_basis(n_features, self.subsample_size, rng)
            else:
                basis = rng.standard_normal((n_features, self.subsample_size))
            X_proj = X @ basis
            model = IsolationForest(
                n_estimators=self.n_trees,
                max_samples=min(self.subsample_size, X.shape[0]),
                random_state=int(rng.integers(0, 2 ** 31)),
            )
            model.fit(X_proj)
            self.projections.append(basis)
            self.models.append(model)

        self._score_min = []
        self._score_max = []
        all_train_scores = np.empty((X.shape[0], len(self.models)))
        for i, (basis, model) in enumerate(zip(self.projections, self.models)):
            X_proj = X @ basis
            raw = model.score_samples(X_proj)
            s_min = float(np.min(raw))
            s_max = float(np.max(raw))
            self._score_min.append(s_min)
            self._score_max.append(s_max)
            rng_val = s_max - s_min
            if rng_val < 1e-12:
                all_train_scores[:, i] = 1.0
            else:
                all_train_scores[:, i] = np.clip((raw - s_min) / rng_val, 0.0, 1.0)

        mean_score = np.mean(all_train_scores, axis=1)
        deviation = np.std(all_train_scores, axis=1)
        self._dev_min = float(np.min(deviation))
        self._dev_max = float(np.max(deviation))
        dev_normalized = self._fixed_normalize(deviation)
        composite = (
            (1.0 - self.deviation_weight) * mean_score
            + self.deviation_weight * dev_normalized
        )
        self._threshold = float(np.median(composite))
        self._is_fitted = True

    def _compute_composite(self, X: np.ndarray) -> np.ndarray:
        """Compute composite anomaly scores for X using stored normalization parameters."""
        n_samples = X.shape[0]
        all_scores = np.empty((n_samples, len(self.models)))
        for i, (basis, model) in enumerate(zip(self.projections, self.models)):
            X_proj = X @ basis
            raw = model.score_samples(X_proj)
            all_scores[:, i] = self._normalize_subspace(raw, i)
        mean_score = np.mean(all_scores, axis=1)
        deviation = np.std(all_scores, axis=1)
        dev_normalized = self._fixed_normalize(deviation)
        composite = (
            (1.0 - self.deviation_weight) * mean_score
            + self.deviation_weight * dev_normalized
        )
        return composite

    def score_continuous(self, X: np.ndarray) -> np.ndarray:
        """Return a 1-D float64 array of per-sample composite anomaly scores for X."""
        if not self._is_fitted:
            raise RuntimeError(
                "Detector must be fitted before scoring. Call fit() first."
            )
        n_samples = X.shape[0]
        if n_samples == 0:
            return np.empty(0, dtype=np.float64)
        return self._compute_composite(X)

    def score(self, X: np.ndarray) -> list[tuple[int, int]]:
        """Compute per-sample anomaly labels for X."""
        if not self._is_fitted:
            raise RuntimeError(
                "Detector must be fitted before scoring. Call fit() first."
            )
        n_samples = X.shape[0]
        if n_samples == 0:
            return []
        composite = self._compute_composite(X)
        labels = [1 if float(s) >= self._threshold else 0 for s in composite]
        return [(i, label) for i, label in enumerate(labels)]


def _generate_orthonormal_basis(
    n_features: int, n_components: int, rng: np.random.Generator
) -> np.ndarray:
    """Generate a random orthonormal basis of shape (n_features, n_components) via QR decomposition."""
    random_matrix = rng.standard_normal((n_features, n_components))
    basis, _ = np.linalg.qr(random_matrix)
    return basis


def _normalize_to_unit(arr: np.ndarray) -> np.ndarray:
    """Min-max normalize array to [0, 1]; if range is zero, return zeros."""
    min_val = np.min(arr)
    max_val = np.max(arr)
    arr_range = max_val - min_val
    if arr_range < 1e-12:
        return np.zeros_like(arr)
    return (arr - min_val) / arr_range
