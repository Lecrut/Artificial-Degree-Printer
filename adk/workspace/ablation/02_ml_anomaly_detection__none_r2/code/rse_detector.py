"""Implements the Random Subspace Ensemble (RSE) anomaly detector: builds an ensemble of per-subspace Z-score detectors on random channel subsets, aggregates their anomaly scores via median, and thresholds the aggregated score for final binary detection, with the decision threshold calibrated on training data to ensure non-trivial detection performance."""
import numpy as np
from parameters import RSE_N_SUBSPACES, RSE_SUBSPACE_DIM

RSE_AGGREGATION_PERCENTILE: float = 50.0
RSE_CALIBRATION_PERCENTILE: float = 95.0


class RSEDetector:
    """Random Subspace Ensemble detector: constructs RSE_N_SUBSPACES detectors, each operating on a random subset of RSE_SUBSPACE_DIM channels, computes per-observation Z-score anomaly magnitude on each subspace, aggregates via the median across subspaces, and thresholds the aggregated score (calibrated on training data) to produce binary anomaly labels."""

    n_subspaces: int
    subspace_dim: int
    aggregation_percentile: float
    calibration_percentile: float

    def __init__(self, n_subspaces: int = RSE_N_SUBSPACES, subspace_dim: int = RSE_SUBSPACE_DIM, aggregation_percentile: float = RSE_AGGREGATION_PERCENTILE, calibration_percentile: float = RSE_CALIBRATION_PERCENTILE) -> None:
        """Initialises the RSE detector. Parameters n_subspaces, subspace_dim, aggregation_percentile and calibration_percentile are stored as instance attributes for use in fit and predict. No randomness is consumed at construction time; all random channel-subset selection is deferred to fit. calibration_percentile controls which quantile of the training-data aggregated-score distribution becomes the decision threshold in fit (default 95th percentile)."""
        self.n_subspaces: int = n_subspaces
        self.subspace_dim: int = subspace_dim
        self.aggregation_percentile: float = aggregation_percentile
        self.calibration_percentile: float = calibration_percentile

    def fit(self, train_data: np.ndarray) -> None:
        """Fits the detector on training data of shape (n_train, n_channels). Steps: (1) compute per-channel mean and standard deviation from train_data with a 1e-12 epsilon floor on std; (2) use a numpy random number generator (created with np.random.default_rng, seeded deterministically with seed 0) to select n_subspaces random channel subsets, each of size subspace_dim -- subsets are drawn without replacement of indices within each subset but independently across subsets, and may overlap; (3) compute the aggregated anomaly score for every training observation using the same procedure as predict but without thresholding; (4) set the decision threshold to the calibration_percentile-th percentile of those training aggregated scores, so that approximately (100 - calibration_percentile) percent of training observations would be flagged, ensuring the threshold is data-adaptive and avoids the all-zero prediction problem that occurs with a fixed absolute Z-score threshold. Stores per-channel statistics, selected channel indices, and the calibrated threshold internally. Calling fit again replaces all previous state. train_data must have more rows than subspace_dim."""
        n_channels: int = train_data.shape[1]
        if self.subspace_dim >= n_channels:
            raise ValueError('subspace_dim must be less than n_channels')
        self._channel_mean: np.ndarray = np.mean(train_data, axis=0)
        self._channel_std: np.ndarray = np.maximum(np.std(train_data, axis=0), 1e-12)
        rng = np.random.default_rng(0)
        self._subspaces: list[np.ndarray] = [
            rng.choice(n_channels, size=self.subspace_dim, replace=False)
            for _ in range(self.n_subspaces)
        ]
        abs_z_train: np.ndarray = np.abs(
            (train_data - self._channel_mean) / self._channel_std
        )
        subspace_scores_train: np.ndarray = np.empty(
            (train_data.shape[0], self.n_subspaces)
        )
        for j, subset in enumerate(self._subspaces):
            subspace_scores_train[:, j] = np.median(
                abs_z_train[:, subset], axis=1
            )
        aggregated_train: np.ndarray = np.percentile(
            subspace_scores_train, self.aggregation_percentile, axis=1
        )
        self._threshold: float = float(
            np.percentile(aggregated_train, self.calibration_percentile)
        )

    def predict(self, data: np.ndarray) -> list[int]:
        """Predicts binary anomaly labels for data of shape (n_samples, n_channels). For each observation: (1) compute per-channel absolute Z-score using the mean and standard deviation learned during fit; (2) for each of the n_subspaces channel subsets, compute the anomaly magnitude as the median of the per-channel absolute Z-scores restricted to that subset's channels; (3) aggregate across all n_subspaces by taking the percentile given by aggregation_percentile (default 50th, i.e. median) of the n_subspaces anomaly magnitudes; (4) label the observation as 1 (anomaly) if the aggregated score strictly exceeds the calibrated threshold learned during fit, else 0. Returns a list[int] of length n_samples with values in {0, 1}. fit must be called before predict; if fit has not been called, raises RuntimeError."""
        if not hasattr(self, '_channel_mean') or not hasattr(self, '_subspaces'):
            raise RuntimeError('fit must be called before predict')
        n_samples: int = data.shape[0]
        abs_z_scores: np.ndarray = np.abs(
            (data - self._channel_mean) / self._channel_std
        )
        subspace_scores: np.ndarray = np.empty(
            (n_samples, self.n_subspaces)
        )
        for j, subset in enumerate(self._subspaces):
            subspace_scores[:, j] = np.median(abs_z_scores[:, subset], axis=1)
        aggregated: np.ndarray = np.percentile(
            subspace_scores, self.aggregation_percentile, axis=1
        )
        return [1 if score > self._threshold else 0 for score in aggregated]
