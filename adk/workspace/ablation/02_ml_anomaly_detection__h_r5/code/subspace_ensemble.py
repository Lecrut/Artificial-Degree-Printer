"""Implement the proposed random-subspace ensemble anomaly detector that trains per-subspace Z-score detectors on random channel subsets and aggregates predictions via median-based voting to produce robust anomaly scores and binary labels."""
from typing import Optional
import numpy as np
from parameters import ENSEMBLE_SIZE, N_CHANNELS, SUBSPACE_FRACTION, ZSCORE_THRESHOLD


class RandomSubspaceEnsemble:
    """Random-subspace ensemble anomaly detector that trains independent Z-score detectors on random channel subsets and aggregates their scores into a single per-timestep score via the median, producing anomaly predictions robust to channel-specific noise and partial anomalies."""
    subsample_fraction: float = SUBSPACE_FRACTION
    ensemble_size: int = ENSEMBLE_SIZE
    threshold: float = ZSCORE_THRESHOLD

    def __init__(
        self,
        subsample_fraction: float = SUBSPACE_FRACTION,
        ensemble_size: int = ENSEMBLE_SIZE,
        threshold: float = ZSCORE_THRESHOLD,
    ) -> None:
        """Initialize the ensemble with the fraction of channels each subspace detector observes
        (subsample_fraction in (0, 1]), the number of subspace detectors (ensemble_size >= 1),
        and the anomaly decision threshold applied to the aggregated median score (threshold > 0).
        Raises ValueError if any parameter is out of range."""
        if not 0.0 < subsample_fraction <= 1.0:
            raise ValueError(
                f"subsample_fraction must be in (0, 1], got {subsample_fraction}"
            )
        if ensemble_size < 1:
            raise ValueError(f"ensemble_size must be >= 1, got {ensemble_size}")
        if threshold <= 0.0:
            raise ValueError(f"threshold must be > 0, got {threshold}")
        self.subsample_fraction = subsample_fraction
        self.ensemble_size = ensemble_size
        self.threshold = threshold

    def fit(self, train_data: np.ndarray) -> None:
        """Fit the ensemble on anomaly-free training data. train_data is a 2-D numpy array of shape
        (n_timesteps, n_channels) where each column represents one physiological channel.
        For each of ensemble_size random channel subspaces (generated using a fixed internal seed
        derived from the data dimensions and subsample_fraction), compute per-channel mean and
        standard deviation from the columns within that subspace using the corresponding rows of
        train_data. Store all subspace channel-index tuples and their learned statistics.
        Raises ValueError if train_data is not 2-D or has fewer rows than 2."""
        if train_data.ndim != 2:
            raise ValueError("train_data must be a 2-D array")
        n_timesteps, n_channels = train_data.shape
        if n_timesteps < 2:
            raise ValueError("train_data must have at least 2 rows")

        subsample_size: int = max(1, int(n_channels * self.subsample_fraction))

        # When subsample_fraction == 1.0, every subspace covers all channels,
        # so all detectors are identical and median-aggregation degenerates
        # to a single all-channel Z-score detector. In that case use only
        # one detector to avoid redundant computation while preserving
        # identical output.
        if subsample_size == n_channels:
            effective_ensemble_size = 1
        else:
            effective_ensemble_size = self.ensemble_size

        frac_bits = int(self.subsample_fraction * 1000000.0)
        _FIT_SEED = (
            n_channels * 7919 + frac_bits * 104729 + effective_ensemble_size
        ) % 2**31

        subspaces: list[tuple[int, ...]] = generate_random_subspaces(
            n_channels, subsample_size, effective_ensemble_size, _FIT_SEED
        )
        self._subspaces: list[tuple[int, ...]] = subspaces

        means: list[np.ndarray] = []
        stds: list[np.ndarray] = []
        for cols in subspaces:
            col_data = train_data[:, cols]
            means.append(np.mean(col_data, axis=0))
            stds.append(np.std(col_data, axis=0, ddof=0))
        self._means: list[np.ndarray] = means
        self._stds: list[np.ndarray] = stds
        self._n_channels: int = n_channels

    def predict_scores(self, test_data: np.ndarray) -> np.ndarray:
        """Compute per-timestep anomaly scores for test_data (2-D array of shape
        (n_timesteps, n_channels)). For each fitted subspace, compute per-channel
        absolute Z-scores using stored statistics, take the maximum across the
        subspace channels to get a per-subspace score vector, then aggregate
        across all subspaces by taking the element-wise median. Return a 1-D
        float array of length n_timesteps containing the aggregated scores.
        All values are non-negative. Raises ValueError if test_data shape is
        incompatible with fitted subspaces (column count must match the number
        of channels seen during fit)."""
        if not hasattr(self, "_subspaces"):
            raise ValueError("Model must be fitted before calling predict_scores")
        if test_data.ndim != 2:
            raise ValueError("test_data must be a 2-D array")
        if test_data.shape[1] != self._n_channels:
            raise ValueError(
                f"test_data has {test_data.shape[1]} channels but expected {self._n_channels}"
            )
        n_timesteps = test_data.shape[0]
        if n_timesteps == 0:
            return np.array([], dtype=np.float64)

        subspace_scores: list[np.ndarray] = []
        for cols, mean, std in zip(self._subspaces, self._means, self._stds):
            col_data = test_data[:, cols]
            std_safe = np.where(std < 1e-12, 1.0, std)
            z_scores = np.abs((col_data - mean) / std_safe)
            max_scores = np.max(z_scores, axis=1)
            subspace_scores.append(max_scores)

        all_scores = np.column_stack(subspace_scores)
        aggregated = np.median(all_scores, axis=1)
        return aggregated

    def predict_labels(self, test_data: np.ndarray) -> np.ndarray:
        """Predict binary anomaly labels for test_data (2-D array of shape
        (n_timesteps, n_channels)). First compute anomaly scores via
        predict_scores, then label timestep t as anomalous (1) if its
        aggregated score exceeds the configured threshold, otherwise as normal
        (0). Return a 1-D int array of length n_timesteps with values in {0, 1}.
        Edge case: if all scores are below threshold, returns all zeros;
        if test_data has zero rows, returns an empty array."""
        scores = self.predict_scores(test_data)
        if scores.size == 0:
            return np.array([], dtype=int)
        return (scores > self.threshold).astype(int)


def generate_random_subspaces(
    n_channels: int, subsample_size: int, n_subspaces: int, seed: int
) -> list:
    """Generate a list of n_subspaces random channel subsets, each containing
    exactly subsample_size distinct channel indices drawn from the range
    [0, n_channels). Each subset is returned as a sorted tuple of ints.
    Two calls with the same arguments and seed produce identical results;
    different seeds produce different subsets. Returns an empty list when
    n_subspaces is 0. Raises ValueError when subsample_size > n_channels,
    subsample_size < 1, or n_subspaces < 0."""
    if subsample_size < 1:
        raise ValueError("subsample_size must be at least 1")
    if subsample_size > n_channels:
        raise ValueError("subsample_size must not exceed n_channels")
    if n_subspaces < 0:
        raise ValueError("n_subspaces must be non-negative")
    if n_subspaces == 0:
        return []

    rng = np.random.default_rng(seed)
    subspaces: list[tuple[int, ...]] = []
    for _ in range(n_subspaces):
        indices = rng.choice(n_channels, size=subsample_size, replace=False)
        subspaces.append(tuple(sorted((int(i) for i in indices))))
    return subspaces
