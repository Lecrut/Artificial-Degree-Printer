"""Detektor bazowy działający na losowej podprzestrzeni kanałów z odległością Mahalanobisa jako miarą anomalii."""
import numpy as np
from typing import Optional
from parameters import SUBSPACE_FRACTION_LEVELS, RANDOM_SEEDS
DEFAULT_SUBSPACE_FRACTION: float = SUBSPACE_FRACTION_LEVELS[1]
DEFAULT_RNG_SEED: int = RANDOM_SEEDS[0]
COVARIANCE_REGULARIZATION: float = 1e-06

class MahalanobisSubspaceDetector:
    """Detektor anomalii działający na losowym podzbiorze kanałów; uczy się rozkładu danych normalnych (średnia i macierz kowariancji) na wybranej podprzestrzeni i scoringuje nowe próbki odległością Mahalanobisa. Scores are non-negative floats with no upper bound; a threshold such as ZSCORE_THRESHOLD from parameters.py is applied externally by the caller."""
    subspace_fraction: float = DEFAULT_SUBSPACE_FRACTION
    rng_seed: int = DEFAULT_RNG_SEED
    _n_channels: Optional[int] = None
    _channel_indices: Optional[np.ndarray] = None
    _mean: Optional[np.ndarray] = None
    _cov_inv: Optional[np.ndarray] = None

    def __init__(self, subspace_fraction: float=DEFAULT_SUBSPACE_FRACTION, rng_seed: int=DEFAULT_RNG_SEED) -> None:
        """Initialises the detector with the fraction of channels to use as the random subspace and the random seed for reproducibility. subspace_fraction must be in (0, 1]; the actual number of selected channels is ceil(subspace_fraction * n_channels), determined at fit time. Two calls to fit() with the same rng_seed and same data dimensions produce the same channel subset."""
        if not 0 < subspace_fraction <= 1:
            raise ValueError('subspace_fraction must be in (0, 1]')
        self.subspace_fraction = subspace_fraction
        self.rng_seed = rng_seed
        self._n_channels = None
        self._channel_indices = None
        self._mean = None
        self._cov_inv = None

    def fit(self, train_data: np.ndarray) -> None:
        """Accepts a 2D numpy array of shape (n_samples, n_channels) representing training data (normal, non-anomalous samples). Randomly selects a subset of channels of size ceil(subspace_fraction * n_channels) using a numpy Generator seeded with rng_seed, computes the mean vector and covariance matrix on that subspace, and stores the inverse of the regularised covariance matrix (regularised by adding COVARIANCE_REGULARIZATION * I to the diagonal). Overwrites any previous fit. After fit, _n_channels, _channel_indices, _mean, and _cov_inv are set. Raises ValueError if train_data has fewer than n_channels rows or fewer than 2 columns."""
        import math
        if train_data.ndim != 2:
            raise ValueError('train_data must be a 2D array')
        n_samples, n_channels = train_data.shape
        if n_channels < 2:
            raise ValueError('train_data must have at least 2 columns')
        if n_samples < n_channels:
            raise ValueError('train_data must have at least n_channels rows')
        n_subspace = math.ceil(self.subspace_fraction * n_channels)
        rng = np.random.default_rng(self.rng_seed)
        channel_indices = rng.choice(n_channels, size=n_subspace, replace=False)
        channel_indices.sort()
        subspace_data = train_data[:, channel_indices]
        mean = np.mean(subspace_data, axis=0)
        cov = np.cov(subspace_data, rowvar=False)
        cov = cov + COVARIANCE_REGULARIZATION * np.eye(n_subspace)
        cov_inv = np.linalg.inv(cov)
        self._n_channels = n_channels
        self._channel_indices = channel_indices
        self._mean = mean
        self._cov_inv = cov_inv

    def score(self, test_data: np.ndarray) -> np.ndarray:
        """Accepts a 2D numpy array of shape (n_samples, n_channels) where n_channels matches the training data. Projects each sample onto the previously fitted subspace using _channel_indices, then computes the Mahalanobis distance of each projected sample using the stored mean and inverse covariance (sqrt of the quadratic form). Returns a 1D numpy array of shape (n_samples,) with non-negative float scores; higher scores indicate higher anomaly likelihood. Raises RuntimeError if called before fit(). Returns an empty array (shape (0,)) if test_data has zero rows."""
        if self._mean is None or self._cov_inv is None or self._channel_indices is None:
            raise RuntimeError('Detector must be fitted before scoring. Call fit() first.')
        if test_data.ndim != 2:
            raise ValueError('test_data must be a 2D array')
        n_samples, n_channels = test_data.shape
        if n_samples == 0:
            return np.empty(0, dtype=np.float64)
        if n_channels != self._n_channels:
            raise ValueError(f'test_data has {n_channels} channels but model was fitted on {self._n_channels}')
        subspace_test = test_data[:, self._channel_indices]
        diff = subspace_test - self._mean
        mahalanobis_sq = np.sum(diff @ self._cov_inv * diff, axis=1)
        mahalanobis_sq = np.maximum(mahalanobis_sq, 0.0)
        return np.sqrt(mahalanobis_sq)
