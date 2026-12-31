"""Komitet losowych podprzestrzeni: budowa zespołu detektorów Mahalanobisa na losowych podzbiorach kanałów i agregacja wyników przez medianę."""
import numpy as np
import math
from parameters import N_SUBSPACES_LEVELS, SUBSPACE_FRACTION_LEVELS, RANDOM_SEEDS
from subspace_detector import MahalanobisSubspaceDetector
DEFAULT_N_SUBSPACES: int = N_SUBSPACES_LEVELS[1]
DEFAULT_SUBSPACE_FRACTION: float = SUBSPACE_FRACTION_LEVELS[1]
DEFAULT_RNG_SEED: int = RANDOM_SEEDS[0]

class RandomSubspaceEnsemble:
    """Komitet detektorów Mahalanobisa działających na losowych podzbiorach kanałów; uczy każdego detektora na osobnym podzbiorze kanałów i agreguje wyniki przez medianę, co zwiększa odporność detekcji anomalii w wielokanałowej telemetrii fizjologicznej."""
    n_subspaces: int
    subspace_fraction: float
    rng_seed: int

    def __init__(self, n_subspaces: int=DEFAULT_N_SUBSPACES, subspace_fraction: float=DEFAULT_SUBSPACE_FRACTION, rng_seed: int=DEFAULT_RNG_SEED) -> None:
        """Initialises the ensemble with the number of subspace detectors, the fraction of channels each detector uses (must be in (0, 1]), and the random seed for reproducibility. Two ensembles constructed with the same rng_seed and data produce identical detectors and identical scores. Stores n_subspaces, subspace_fraction, and rng_seed as public attributes. Creates an empty list of detector slots; detectors are instantiated during fit(). Raises ValueError if subspace_fraction is not in (0, 1] or if n_subspaces < 1."""
        if subspace_fraction <= 0.0 or subspace_fraction > 1.0:
            raise ValueError(f'subspace_fraction must be in (0, 1], got {subspace_fraction}')
        if n_subspaces < 1:
            raise ValueError(f'n_subspaces must be >= 1, got {n_subspaces}')
        self.n_subspaces = n_subspaces
        self.subspace_fraction = subspace_fraction
        self.rng_seed = rng_seed
        self._detectors: list = []
        self._fitted: bool = False

    def fit(self, train_data: np.ndarray) -> None:
        """Accepts a 2D numpy array of shape (n_samples, n_channels) containing normal (non-anomalous) training data. Creates n_subspaces independent MahalanobisSubspaceDetector instances, each initialised with a distinct deterministic rng_seed derived from rng_seed via np.random.SeedSequence(rng_seed).spawn(n_subspaces), and each with the given subspace_fraction. Each detector is then fitted on the full train_data (the detector selects its own random channel subspace internally during fit). Stores the fitted detectors for subsequent scoring. Overwrites any previous fit. After fit(), the ensemble holds n_subspaces fitted MahalanobisSubspaceDetector instances. Raises RuntimeError if train_data is not a 2D array or has fewer than 2 samples."""
        if not isinstance(train_data, np.ndarray) or train_data.ndim != 2:
            raise RuntimeError('train_data must be a 2D numpy array')
        if train_data.shape[0] < 2:
            raise RuntimeError('train_data must have at least 2 samples')
        seed_sequence = np.random.SeedSequence(self.rng_seed)
        child_seeds = seed_sequence.spawn(self.n_subspaces)
        self._detectors = []
        for i in range(self.n_subspaces):
            detector = MahalanobisSubspaceDetector(subspace_fraction=self.subspace_fraction, rng_seed=child_seeds[i].generate_state(1)[0])
            detector.fit(train_data)
            self._detectors.append(detector)
        self._fitted = True

    def score(self, test_data: np.ndarray) -> list:
        """Accepts a 2D numpy array of shape (n_samples, n_channels). Each sample is scored independently by all fitted detectors in the ensemble; each detector returns a 1D array of Mahalanobis distances computed in its own distinct channel subspace. The final anomaly score for each sample is the element-wise median of all detector scores for that sample. Although individual subspace Mahalanobis scores may not be on an identical scale (each detector operates on a distinct random subset of channels with its own mean and covariance), taking the median is a standard and robust ensemble strategy — analogous to random-forest voting — that reduces variance and improves outlier resilience without requiring perfectly calibrated sub-scores. Returns a list of non-negative float scores of length n_samples; higher values indicate higher anomaly likelihood. Raises RuntimeError if called before fit(). Returns an empty list if test_data has zero rows. If the ensemble contains zero fitted detectors (edge case), returns a list of zeros of length n_samples."""
        if not self._fitted:
            raise RuntimeError('Ensemble has not been fitted yet')
        if test_data.shape[0] == 0:
            return []
        if not self._detectors:
            return [0.0] * test_data.shape[0]
        all_scores = np.column_stack([det.score(test_data) for det in self._detectors])
        return np.median(all_scores, axis=1).tolist()
