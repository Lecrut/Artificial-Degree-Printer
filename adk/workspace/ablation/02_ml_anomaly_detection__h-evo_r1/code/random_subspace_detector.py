"""Implement the proposed random subspace ensemble anomaly detector that trains multiple Isolation Forest base detectors on random feature subspaces and aggregates their anomaly scores via per-sample mean Z-normalisation."""
import numpy as np
import sklearn.ensemble

class RandomSubspaceDetector:
    """Random subspace ensemble anomaly detector that trains Isolation Forest on random feature subspaces and aggregates per-sample anomaly scores via mean Z-normalisation across channels within each subspace, then averaged across subspaces."""
    n_subspaces: int
    subspace_dim: int
    seed: int
    subspaces: list[list[int]] | None = None
    base_detectors: list[sklearn.ensemble.IsolationForest] | None = None
    fitted: bool = False

    def __init__(self, n_subspaces: int, subspace_dim: int, seed: int) -> None:
        """Initialise the detector.

    Args:
        n_subspaces: Number of base Isolation Forest detectors in the ensemble; must be a positive integer.
        subspace_dim: Number of channels (features) in each random subspace; must be an integer >= 1.
        seed: Random seed controlling both subspace channel selection and Isolation Forest randomness.

    Raises:
        ValueError: If n_subspaces or subspace_dim is not a valid integer, or subspace_dim < 1.
    """
        if not isinstance(n_subspaces, int) or n_subspaces <= 0:
            raise ValueError(f'n_subspaces must be a positive integer, got {n_subspaces}')
        if not isinstance(subspace_dim, int) or subspace_dim < 1:
            raise ValueError(f'subspace_dim must be an integer >= 1, got {subspace_dim}')
        self.n_subspaces = n_subspaces
        self.subspace_dim = subspace_dim
        self.seed = seed
        self.subspaces: list[list[int]] | None = None
        self.base_detectors: list[sklearn.ensemble.IsolationForest] | None = None
        self.fitted: bool = False

    def fit(self, data: np.ndarray) -> None:
        """Fit the ensemble on training data.

        Args:
            data: 2-D numpy array of shape (n_samples, n_channels).

        Raises:
            ValueError: If subspace_dim > n_channels.
        """
        if data.ndim != 2:
            raise ValueError(f'data must be 2-D, got shape {data.shape}')
        n_samples, n_channels = data.shape
        if self.subspace_dim > n_channels:
            raise ValueError(f'subspace_dim ({self.subspace_dim}) cannot exceed n_channels ({n_channels})')
        rng = np.random.default_rng(self.seed)
        self.subspaces = []
        self.base_detectors = []
        for i in range(self.n_subspaces):
            cols = sorted(rng.choice(n_channels, size=self.subspace_dim, replace=False).tolist())
            self.subspaces.append(cols)
            detector = sklearn.ensemble.IsolationForest(random_state=self.seed + i)
            detector.fit(data[:, cols])
            self.base_detectors.append(detector)
        self.fitted = True

    def score(self, data: np.ndarray) -> np.ndarray:
        """Score each sample in data and return a 1-D numpy array of shape (n_samples,).

    Values are in [0, 1] where higher values indicate higher anomaly likelihood.

    Args:
        data: 2-D array of shape (n_samples, n_channels).

    Returns:
        1-D array of anomaly scores in [0, 1].

    Raises:
        RuntimeError: If called before fit.
    """
        if not self.fitted:
            raise RuntimeError('Detector must be fitted before calling score.')
        assert self.subspaces is not None and self.base_detectors is not None
        all_scores: list[np.ndarray] = []
        for cols, detector in zip(self.subspaces, self.base_detectors):
            sub = data[:, cols]
            mu = sub.mean(axis=1, keepdims=True)
            sd = sub.std(axis=1, keepdims=True)
            z = np.where(sd > 0.0, (sub - mu) / sd, 0.0)
            raw = 1.0 - detector.decision_function(z)
            raw = np.clip(raw, 0.0, 1.0)
            all_scores.append(raw)
        return np.mean(np.stack(all_scores, axis=0), axis=0)
