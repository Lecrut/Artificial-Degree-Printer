"""Generate synthetic multi-channel physiological telemetry data with injected anomalies at known positions and configurable channel subset size."""
import numpy as np
_BASE_MEAN: float = 0.0
_BASE_STD: float = 1.0
_ANOMALY_SHIFT_MIN: float = 3.0
_ANOMALY_SHIFT_MAX: float = 5.0

def generate_dataset(n_samples: int, n_channels: int, anomaly_fraction: float, anomaly_subset_size: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Generate a synthetic multi-channel physiological telemetry dataset with injected anomalies at known positions. Returns a 2-tuple (X, y) where X is a numpy ndarray of shape (n_samples, n_channels) and dtype float64 containing the raw telemetry samples (normal and anomalous), and y is a numpy ndarray of shape (n_samples,) and dtype int8 with binary labels: 0 for normal samples and 1 for anomalous samples. Normal samples are drawn i.i.d. from a multivariate normal distribution with per-channel means and standard deviations in [_BASE_MEAN, _BASE_STD] range, optionally with inter-channel correlations to simulate physiological coupling. Anomalous samples are created by selecting anomaly_subset_size distinct channels at random from the n_channels available channels and injecting a mean shift drawn uniformly from [_ANOMALY_SHIFT_MIN, _ANOMALY_SHIFT_MAX] standard deviations in those channels only, while the remaining channels retain their normal distribution. Exactly round(n_samples * anomaly_fraction) samples are labelled anomalous. The anomaly_subset_size parameter controls the experimental factor: when equal to 1 the anomaly is concentrated in a single channel (hardest for Z-score aggregation), when equal to n_channels all channels are affected (easiest for single-dimension detection). If anomaly_subset_size equals n_channels, all channels are affected for every anomalous sample. If anomaly_subset_size is 1, a single random channel is selected per anomalous sample. The same seed produces the same dataset deterministically. The function raises ValueError if n_samples < 1, n_channels < 1, anomaly_fraction is not in (0, 1), or anomaly_subset_size < 1 or > n_channels."""
    if n_samples < 1:
        raise ValueError('n_samples must be >= 1')
    if n_channels < 1:
        raise ValueError('n_channels must be >= 1')
    if not 0.0 < anomaly_fraction < 1.0:
        raise ValueError('anomaly_fraction must be in (0, 1)')
    if anomaly_subset_size < 1 or anomaly_subset_size > n_channels:
        raise ValueError('anomaly_subset_size must be >= 1 and <= n_channels')
    rng = np.random.default_rng(seed)
    n_anomalous = round(n_samples * anomaly_fraction)
    n_normal = n_samples - n_anomalous
    mean = np.full(n_channels, _BASE_MEAN, dtype=np.float64)
    std = np.full(n_channels, _BASE_STD, dtype=np.float64)
    X_normal = rng.normal(mean, std, size=(n_normal, n_channels))
    if n_anomalous > 0:
        X_anomalous = rng.normal(mean, std, size=(n_anomalous, n_channels))
        for i in range(n_anomalous):
            if anomaly_subset_size == n_channels:
                channels = np.arange(n_channels)
            else:
                channels = rng.choice(n_channels, size=anomaly_subset_size, replace=False)
            shift = rng.uniform(_ANOMALY_SHIFT_MIN, _ANOMALY_SHIFT_MAX, size=anomaly_subset_size) * std[channels]
            X_anomalous[i, channels] += shift
    X = np.concatenate([X_normal, X_anomalous], axis=0).astype(np.float64)
    y = np.concatenate([np.zeros(n_normal, dtype=np.int8), np.ones(n_anomalous, dtype=np.int8)]).astype(np.int8)
    return (X, y)
