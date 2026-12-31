"""Implement the proposed random subspace ensemble anomaly detector that builds detectors on random channel subsets and aggregates predictions via majority voting."""
import numpy as np
from parameters import N_SUBSPACES, SUBSPACE_FRACTION, DETECTOR_THRESHOLD, SEEDS

class RandomSubspaceEnsemble:
    """Ensemble anomaly detector that trains individual Z-score detectors on random subsets of channels and aggregates predictions via majority voting."""
    n_subspaces: int
    subspace_fraction: float
    threshold: float
    seed: int
    _subspaces: list[list[int]]
    _channel_stats: list[dict[str, tuple[float, float]]]
    _is_fitted: bool

    def __init__(self, n_subspaces: int = N_SUBSPACES, subspace_fraction: float = SUBSPACE_FRACTION, threshold: float = DETECTOR_THRESHOLD, seed: int = SEEDS):
        """Initialize the ensemble with the specified number of subspaces, fraction of channels per subspace, Z-score threshold for individual detectors, and random seed for reproducibility. Two instances with identical parameters produce identical subspaces given the same seed. The subspace_fraction determines how many channels each subspace uses: n_channels_per_subspace = max(1, int(n_channels * subspace_fraction)). Does not validate data yet; validation occurs at fit time."""
        self.n_subspaces = n_subspaces
        self.subspace_fraction = subspace_fraction
        self.threshold = threshold
        self.seed = seed
        self._subspaces = []
        self._channel_stats = []
        self._is_fitted = False

    def fit(self, train_data: np.ndarray) -> None:
        """Fit the ensemble on training data to learn per-channel statistics and determine random subspaces.

        train_data is a 2-D numpy array of shape (n_samples, n_channels) where
        each row is one time sample and each column is one channel.
        For each channel (column), compute mean and standard deviation from
        the training rows and store them in _channel_stats as a dict mapping
        channel index to a (mean, std) tuple.  Then select n_subspaces random
        subsets of channel indices, each of size
        max(1, int(n_channels * subspace_fraction)), using numpy random with
        the configured seed, and store them in _subspaces.  Sets _is_fitted
        to True.

        Raises ValueError if train_data is empty, if any column has zero
        standard deviation (indicating degenerate data), or if train_data is
        not two-dimensional.
        """
        if train_data.ndim != 2:
            raise ValueError('train_data must be a two-dimensional array (n_samples, n_channels).')
        n_samples, n_channels = train_data.shape
        if n_samples == 0 or n_channels == 0:
            raise ValueError('train_data must not be empty.')
        means = np.mean(train_data, axis=0)
        stds = np.std(train_data, axis=0)
        for ch in range(n_channels):
            if stds[ch] == 0.0:
                raise ValueError(f'Channel {ch} has zero standard deviation (degenerate data).')
        self._channel_stats = [{str(ch): (float(means[ch]), float(stds[ch]))} for ch in range(n_channels)]
        rng = np.random.default_rng(self.seed)
        subspace_size = max(1, int(n_channels * self.subspace_fraction))
        self._subspaces = [sorted(rng.choice(n_channels, size=subspace_size, replace=False).tolist()) for _ in range(self.n_subspaces)]
        self._is_fitted = True

    def predict(self, test_data: np.ndarray) -> np.ndarray:
        """Predict anomaly labels for test data using majority voting across all fitted subspaces.

        test_data is a 2-D numpy array of shape (n_samples, n_channels) with the same
        channel orientation as train_data (columns are channels).  For each sample row i,
        compute Z-scores for each channel using stored mean and std from _channel_stats.
        For each subspace, flag sample i as anomalous if any channel in that subspace has
        an absolute Z-score exceeding the threshold.  Aggregate across all n_subspaces:
        if more than half of subspaces flag sample i as anomalous, predict 1 (anomaly);
        otherwise predict 0.

        Returns a numpy array of integers of length n_samples with values in {0, 1}.

        Raises RuntimeError if called before fit.
        Raises ValueError if test_data has a different number of channels than was seen
        during fit or if test_data is not two-dimensional.
        The same input always produces the same output (deterministic given fitted state).
        """
        if not self._is_fitted:
            raise RuntimeError('Ensemble must be fit before calling predict.')
        if test_data.ndim != 2:
            raise ValueError('test_data must be a two-dimensional array (n_samples, n_channels).')
        n_samples, n_channels = test_data.shape
        n_train_channels = len(self._channel_stats)
        if n_channels != n_train_channels:
            raise ValueError(f'test_data has {n_channels} channels but the ensemble was fitted with {n_train_channels} channels.')
        z_scores = np.zeros((n_samples, n_channels))
        for ch in range(n_channels):
            mean_ch = self._channel_stats[ch][str(ch)][0]
            std_ch = self._channel_stats[ch][str(ch)][1]
            z_scores[:, ch] = np.abs((test_data[:, ch] - mean_ch) / std_ch)
        votes = np.zeros(n_samples, dtype=int)
        for subspace in self._subspaces:
            max_z = z_scores[:, subspace].max(axis=1)
            votes += (max_z > self.threshold).astype(int)
        predictions = (votes * 2 > self.n_subspaces).astype(int)
        return predictions
