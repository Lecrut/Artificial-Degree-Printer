"""Implements anomaly detection methods returning continuous anomaly scores and binary predictions for threshold-based and score-based evaluation."""
import numpy as np
import parameters


def detect_zscore(signals: np.ndarray, threshold: float) -> tuple[np.ndarray, np.ndarray]:
    """Applies a per-channel z-score anomaly detector independently to each channel of a single multi-channel signal.

    Args:
        signals: Shape (N_CHANNELS, N_SIGNAL_LENGTH) multi-channel telemetry.
        threshold: Z-score threshold for anomaly flagging.

    Returns:
        Tuple of (scores, binary_predictions), both shape (N_SIGNAL_LENGTH,).
        scores: max absolute z-score per sample, range [0, inf).
        binary_predictions: {0.0, 1.0}, 1.0 if max z-score exceeds threshold.
    """
    means: np.ndarray = np.mean(signals, axis=1)
    stds: np.ndarray = np.std(signals, axis=1)
    safe_stds: np.ndarray = np.where(stds == 0.0, 1.0, stds)
    z_scores: np.ndarray = (signals - means[:, np.newaxis]) / safe_stds[:, np.newaxis]
    z_scores = np.where(stds[:, np.newaxis] == 0.0, 0.0, z_scores)
    scores: np.ndarray = np.max(np.abs(z_scores), axis=0)
    binary_predictions: np.ndarray = np.where(scores > threshold, 1.0, 0.0)
    return (scores, binary_predictions)


def detect_rss(signals: np.ndarray, n_subspaces: int, subspace_fraction: float, threshold: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Runs a static Random Subspace ensemble anomaly detector on one signal's channels.

    Args:
        signals: Shape (N_CHANNELS, N_SIGNAL_LENGTH) multi-channel telemetry.
        n_subspaces: Number of random subspaces in the ensemble.
        subspace_fraction: Fraction of channels per subspace.
        threshold: Z-score threshold for per-channel anomaly flagging.
        seed: Random seed for reproducibility.

    Returns:
        Tuple of (scores, binary_predictions), both shape (N_SIGNAL_LENGTH,).
        scores: fraction of subspaces voting anomalous, range [0.0, 1.0].
        binary_predictions: {0.0, 1.0}, 1.0 if majority vote indicates anomaly.
    """
    n_channels: int = signals.shape[0]
    n_samples: int = signals.shape[1]
    subspace_size: int = int(np.ceil(subspace_fraction * n_channels))
    rng: np.random.Generator = np.random.default_rng(seed)
    votes: np.ndarray = np.zeros(n_samples, dtype=np.float64)
    for _ in range(n_subspaces):
        channel_indices: np.ndarray = rng.choice(n_channels, size=subspace_size, replace=False)
        subspace_signals: np.ndarray = signals[channel_indices, :]
        _, subspace_binary = detect_zscore(subspace_signals, threshold)
        votes += subspace_binary
    score: np.ndarray = votes / n_subspaces
    vote_strategy: str = parameters.VOTE_STRATEGY
    if vote_strategy == 'majority':
        binary_predictions: np.ndarray = np.where(score > 0.5, 1.0, 0.0)
    elif vote_strategy == 'any':
        binary_predictions = np.where(votes > 0.0, 1.0, 0.0)
    else:
        raise ValueError(f'Unknown VOTE_STRATEGY: {vote_strategy!r}')
    return (score, binary_predictions)


def detect_adaptive_rss(signals: np.ndarray, n_subspaces: int, threshold: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Runs an adaptive Random Subspace ensemble anomaly detector with dynamic correlation-aware subspace sizing.

    Args:
        signals: Shape (N_CHANNELS, N_SIGNAL_LENGTH) multi-channel telemetry.
        n_subspaces: Number of adaptive random subspaces in the ensemble.
        threshold: Z-score threshold for per-channel anomaly flagging.
        seed: Random seed for reproducibility.

    Returns:
        Tuple of (scores, binary_predictions), both shape (N_SIGNAL_LENGTH,).
        scores: fraction of subspaces voting anomalous, range [0.0, 1.0].
        binary_predictions: {0.0, 1.0}, 1.0 if majority vote indicates anomaly.
    """
    n_channels: int = signals.shape[0]
    n_samples: int = signals.shape[1]
    rng: np.random.Generator = np.random.default_rng(seed)
    centered: np.ndarray = signals - np.mean(signals, axis=1, keepdims=True)
    stds_ch: np.ndarray = np.std(centered, axis=1, keepdims=True)
    stds_safe: np.ndarray = np.where(stds_ch == 0.0, 1.0, stds_ch)
    normalized: np.ndarray = centered / stds_safe
    correlation_matrix: np.ndarray = normalized @ normalized.T / n_samples
    off_diag_mask: np.ndarray = ~np.eye(n_channels, dtype=bool)
    abs_corr: np.ndarray = np.abs(correlation_matrix)
    mean_abs_correlation: float = float(np.mean(abs_corr[off_diag_mask])) if n_channels > 1 else 0.0
    votes: np.ndarray = np.zeros(n_samples, dtype=np.float64)
    for _ in range(n_subspaces):
        subspace_size: int = _correlation_based_subspace_size(n_channels, mean_abs_correlation, rng)
        channel_indices: np.ndarray = rng.choice(n_channels, size=subspace_size, replace=False)
        subspace_signals: np.ndarray = signals[channel_indices, :]
        _, subspace_binary = detect_zscore(subspace_signals, threshold)
        votes += subspace_binary
    score: np.ndarray = votes / n_subspaces
    vote_strategy: str = parameters.VOTE_STRATEGY
    if vote_strategy == 'majority':
        binary_predictions: np.ndarray = np.where(score > 0.5, 1.0, 0.0)
    elif vote_strategy == 'any':
        binary_predictions = np.where(votes > 0.0, 1.0, 0.0)
    else:
        raise ValueError(f'Unknown VOTE_STRATEGY: {vote_strategy!r}')
    return (score, binary_predictions)


def _correlation_based_subspace_size(n_channels: int, mean_abs_correlation: float, rng: np.random.Generator) -> int:
    """Computes the subspace size for one adaptive-RSS iteration based on channel correlation structure.

    Uses three tiers: HIGH fraction for strongly correlated groups
    (>= CORRELATION_THRESHOLD), MID for moderate groups (>= half the threshold),
    and LOW for weakly correlated channels, each clamped between the minimum
    (BOUND) and maximum (HIGH) allowed sizes.

    Args:
        n_channels: Total number of channels available.
        mean_abs_correlation: Mean absolute off-diagonal Pearson correlation.
        rng: Random number generator for per-iteration jitter.

    Returns:
        Subspace size as an integer clamped to [ceil(BOUND*N), ceil(HIGH*N)].
    """
    _JITTER_SCALE: float = parameters.SUBSPACE_FRACTION_BOUND
    min_size: int = max(1, int(np.ceil(parameters.SUBSPACE_FRACTION_BOUND * n_channels)))
    max_size: int = max(min_size, int(np.ceil(parameters.SUBSPACE_FRACTION_HIGH * n_channels)))
    if mean_abs_correlation >= parameters.CORRELATION_THRESHOLD:
        base_fraction: float = parameters.SUBSPACE_FRACTION_HIGH
    elif mean_abs_correlation >= parameters.CORRELATION_THRESHOLD / 2.0:
        base_fraction = parameters.SUBSPACE_FRACTION_MID
    else:
        base_fraction = parameters.SUBSPACE_FRACTION_LOW
    jitter: float = rng.uniform(-_JITTER_SCALE, _JITTER_SCALE)
    fraction: float = float(np.clip(base_fraction + jitter, 0.0, 1.0))
    raw_size: int = int(np.ceil(fraction * n_channels))
    return max(min_size, min(max_size, raw_size))
