"""Implements the proposed random subspace ensemble with adaptive inter-channel coherence weighting: builds an ensemble of subspace detectors on random channel subsets and dynamically weights them by cross-channel consistency of anomaly scores."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, SUBSPACE_FRACTION, N_ESTIMATORS, COHERENCE_POWER, COHERENCE_WEIGHT_FLOOR, ZSCORE_THRESHOLD, ROLLING_WINDOW, MAD_SCALE_FACTOR
_SUBSPACE_SIZE: int = int(N_CHANNELS * SUBSPACE_FRACTION)
_N_ESTIMATORS: int = N_ESTIMATORS
_COHERENCE_POWER: float = COHERENCE_POWER
_WEIGHT_FLOOR: float = COHERENCE_WEIGHT_FLOOR
_VOTE_THRESHOLD: float = 0.5
_SCORE_HIGH: float = 1000.0
_ROLLING_WINDOW: int = ROLLING_WINDOW
_ZSCORE_THRESHOLD: float = ZSCORE_THRESHOLD
_MAD_SCALE_FACTOR: float = MAD_SCALE_FACTOR
_EPS: float = 1e-10

class RandomSubspaceEnsemble:
    """A random subspace ensemble anomaly detector that creates N_ESTIMATORS subspace detectors on random channel subsets and combines their scores with adaptive inter-channel coherence weights, so that detectors whose scores align well with cross-channel consensus receive higher weight during scoring."""

    def __init__(self, seed: int=0) -> None:
        """Initialises the ensemble with a random seed for reproducibility."""
        self._rng: np.random.Generator = np.random.default_rng(seed)
        self._channel_indices: list[list[int]] = []

    def fit(self, train_signal: list) -> None:
        """Builds the ensemble on the channel-major training signal.

        train_signal is channel-major (n_channels, n_samples). For each detector,
        a random subset of channel indices is drawn. Previous fit state is replaced.
        """
        self._channel_indices = []
        for _ in range(_N_ESTIMATORS):
            indices: list[int] = sorted(self._rng.choice(N_CHANNELS, size=_SUBSPACE_SIZE, replace=False).tolist())
            self._channel_indices.append(indices)

    def predict(self, test_signal: list) -> list[int]:
        """Returns a list of binary anomaly labels (int, values in {0, 1}).

    Length equals len(test_signal[0]). Computes fresh rolling median/MAD
    robust-z scores on the test signal per subspace (local statistics),
    thresholds at ZSCORE_THRESHOLD, then combines via coherence-weighted
    voting across detectors.
    """
        if not test_signal or not test_signal[0]:
            return []
        n_samples: int = len(test_signal[0])
        test_T = np.asarray(test_signal, dtype=np.float64).T
        all_labels = np.array([_subspace_binary_scores(test_T, idx) for idx in self._channel_indices], dtype=np.float64)
        all_scores = np.array([_subspace_continuous_scores(test_T, idx) for idx in self._channel_indices], dtype=np.float64)
        weights: np.ndarray = _compute_coherence_weights(all_scores)
        safe_weight_sums = np.where(weights.sum(axis=0) > 0.0, weights.sum(axis=0), 1.0)
        weighted_votes = (weights * all_labels).sum(axis=0) / safe_weight_sums
        return [1 if v > _VOTE_THRESHOLD else 0 for v in weighted_votes.tolist()]

    def score(self, test_signal: list) -> list[float]:
        """Returns a list of continuous anomaly scores (float in [0, inf)).

    Length equals len(test_signal[0]). Computes fresh rolling median/MAD
    robust-z scores on the test signal per subspace (local statistics),
    then combines via coherence-weighted averaging across detectors.
    """
        if not test_signal or not test_signal[0]:
            return []
        n_samples: int = len(test_signal[0])
        test_T = np.asarray(test_signal, dtype=np.float64).T
        all_scores = np.array([_subspace_continuous_scores(test_T, idx) for idx in self._channel_indices], dtype=np.float64)
        weights: np.ndarray = _compute_coherence_weights(all_scores)
        weighted_scores = (weights * all_scores).sum(axis=0)
        return [float(s) for s in weighted_scores.tolist()]

def _compute_coherence_weights(all_scores: np.ndarray) -> np.ndarray:
    """Computes per-time-point coherence weights via consensus alignment.

    For each detector i and time point t, weight_i is the fraction of all
    detectors whose score at t is at or above detector i's own score, raised
    to the power _COHERENCE_POWER. Weights are floored at _WEIGHT_FLOOR and
    normalized to sum to 1 across detectors at each time point.

    Args:
        all_scores: Array of shape (n_estimators, n_samples) with per-detector scores.

    Returns:
        Array of shape (n_estimators, n_samples) with normalised coherence weights.
    """
    n_estimators: int = all_scores.shape[0]
    if n_estimators <= 1:
        return np.ones_like(all_scores)
    raw_weights: np.ndarray = np.ones_like(all_scores, dtype=np.float64)
    for i in range(n_estimators):
        ge_own: np.ndarray = (all_scores >= all_scores[i][np.newaxis, :]).sum(axis=0).astype(np.float64)
        raw_weights[i] = (ge_own / float(n_estimators)) ** _COHERENCE_POWER
    floored: np.ndarray = np.maximum(raw_weights, _WEIGHT_FLOOR)
    col_sums: np.ndarray = floored.sum(axis=0)
    safe_sums: np.ndarray = np.where(col_sums > 0.0, col_sums, 1.0)
    return floored / safe_sums[np.newaxis, :]

def _subspace_continuous_scores(signal_T: np.ndarray, channel_indices: list) -> np.ndarray:
    """Computes continuous robust-z anomaly scores for a subspace using local rolling statistics.

    For each channel in the subspace, computes rolling median and MAD over
    _ROLLING_WINDOW samples, derives robust-z, and returns the per-sample
    maximum across subspace channels (not mean) so that a single anomalous
    channel is not diluted by normal ones.
    """
    n_samples: int = signal_T.shape[0]
    half_w: int = _ROLLING_WINDOW // 2
    pad_before: int = min(half_w, n_samples - 1)
    pad_after: int = n_samples - 1 - pad_before
    ch_scores: list[np.ndarray] = []
    for ch_idx in channel_indices:
        col = signal_T[:, ch_idx]
        padded = np.pad(col, (pad_before, pad_after), mode='reflect')
        rolling_med = np.array([np.median(padded[t:t + _ROLLING_WINDOW]) for t in range(n_samples)], dtype=np.float64)
        rolling_mad = np.array([np.median(np.abs(padded[t:t + _ROLLING_WINDOW] - rolling_med[i])) for i, t in enumerate(range(n_samples))], dtype=np.float64)
        denom = rolling_mad * _MAD_SCALE_FACTOR
        residual = np.abs(col - rolling_med)
        robust_z = np.where(denom > _EPS, residual / denom, np.where(residual > _EPS, _SCORE_HIGH, 0.0))
        ch_scores.append(robust_z)
    return np.max(ch_scores, axis=0)

def _subspace_binary_scores(signal_T: np.ndarray, channel_indices: list) -> np.ndarray:
    """Computes binary anomaly labels for a subspace using local rolling statistics.

    A sample is labelled anomalous (1) if its robust-z score (computed per
    channel via _subspace_continuous_scores) exceeds _ZSCORE_THRESHOLD;
    otherwise 0.
    """
    n_samples: int = signal_T.shape[0]
    half_w: int = _ROLLING_WINDOW // 2
    pad_before: int = min(half_w, n_samples - 1)
    pad_after: int = n_samples - 1 - pad_before
    for ch_idx in channel_indices:
        col = signal_T[:, ch_idx]
        padded = np.pad(col, (pad_before, pad_after), mode='reflect')
        rolling_med = np.array([np.median(padded[t:t + _ROLLING_WINDOW]) for t in range(n_samples)], dtype=np.float64)
        rolling_mad = np.array([np.median(np.abs(padded[t:t + _ROLLING_WINDOW] - rolling_med[i])) for i, t in enumerate(range(n_samples))], dtype=np.float64)
        denom = rolling_mad * _MAD_SCALE_FACTOR
        residual = np.abs(col - rolling_med)
        robust_z = np.where(denom > _EPS, residual / denom, np.where(residual > _EPS, _SCORE_HIGH, 0.0))
        if np.any(robust_z > _ZSCORE_THRESHOLD):
            labels = np.zeros(n_samples, dtype=np.float64)
            labels[robust_z > _ZSCORE_THRESHOLD] = 1.0
            return labels
    return np.zeros(n_samples, dtype=np.float64)
