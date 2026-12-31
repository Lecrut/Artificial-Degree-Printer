"""Generates synthetic multi-channel physiological telemetry data with inter-channel correlations from mixed distributions and injects anomalies of configurable types and severities at known positions."""
import numpy as np
from typing import Union

def generate_dataset(n_channels: int, n_samples: int, anomaly_rate: float, anomaly_type: str, severity: str, seed: int) -> dict:
    """Generates a synthetic multi-channel physiological telemetry dataset with injected anomalies.

    Args:
        n_channels: Number of telemetry channels (4-6 typical).
        n_samples: Total number of samples to generate.
        anomaly_rate: Proportion of anomalous samples in [0, 1].
        anomaly_type: Type of anomaly ('amplitude_spike', 'drift', 'correlation_break', 'impulsive_noise').
        severity: Severity level ('low', 'medium', 'high').
        seed: Random seed for reproducibility.

    Returns:
        Dictionary with keys 'X' (shape n_samples x n_channels float64) and 'y_true' (shape n_samples int32).
    """
    _CHANNEL_MEANS = [75.0, 120.0, 97.5, 16.0, 36.8, 72.0]
    _CHANNEL_STDS = [15.0, 12.0, 1.5, 4.0, 0.3, 3.0]
    _GAUSSIAN_MIXTURE_PROB = 0.6
    _UNIFORM_AMPLITUDE = 0.5
    _MIXTURE_WEIGHT_SCALE = 0.5
    rng = np.random.RandomState(seed)
    d = max(n_channels, 1)
    if d >= 2:
        B = np.zeros((d, d))
        for i in range(d):
            B[i, i] = rng.uniform(0.5, 2.0)
            for j in range(i):
                B[i, j] = rng.uniform(-0.3, 0.3)
                B[j, i] = B[i, j]
        corr = B @ B
        std_devs = np.sqrt(np.diag(corr))
        corr = corr / np.outer(std_devs, std_devs)
        np.fill_diagonal(corr, 1.0)
        eigenvalues = np.linalg.eigvalsh(corr)
        if np.any(eigenvalues < 1e-10):
            corr = np.eye(d)
        try:
            L = np.linalg.cholesky(corr)
        except np.linalg.LinAlgError:
            L = np.eye(d)
    else:
        L = np.eye(1)
        corr = np.eye(1)
    mixture_weights = rng.uniform(0, 1, size=(n_samples, d))
    is_gaussian = rng.rand(n_samples, d) < _GAUSSIAN_MIXTURE_PROB
    gauss_samples = rng.randn(n_samples, d)
    uniform_samples = rng.uniform(-1.0, 1.0, size=(n_samples, d)) * _UNIFORM_AMPLITUDE
    normal_raw = np.where(is_gaussian, gauss_samples * (_MIXTURE_WEIGHT_SCALE + (1.0 - _MIXTURE_WEIGHT_SCALE) * mixture_weights), uniform_samples * (_MIXTURE_WEIGHT_SCALE + (1.0 - _MIXTURE_WEIGHT_SCALE) * mixture_weights))
    X_normal = normal_raw @ L.T
    channel_means = np.array(_CHANNEL_MEANS[:d])
    channel_stds = np.array(_CHANNEL_STDS[:d])
    X = X_normal * channel_stds + channel_means
    y_true = np.zeros(n_samples, dtype=np.int32)
    n_anomalies = int(n_samples * anomaly_rate)
    anomaly_indices = np.array([], dtype=np.int32)
    if n_anomalies > 0 and n_samples > 0:
        anomaly_indices = rng.choice(n_samples, size=n_anomalies, replace=False)
        anomaly_indices.sort()
        y_true[anomaly_indices] = 1
    severity_multiplier = _get_severity_multiplier(severity)
    if n_anomalies > 0 and len(anomaly_indices) > 0:
        X = _inject_anomalies(X, anomaly_indices, anomaly_type, severity_multiplier, rng, d, channel_stds)
    return {'X': X.astype(np.float64), 'y_true': y_true}

def _get_severity_multiplier(severity: str) -> float:
    """Returns the severity multiplier for anomaly injection.

    Args:
        severity: One of 'low', 'medium', 'high'.

    Returns:
        Float multiplier controlling anomaly magnitude.
    """
    _SEVERITY_MULTIPLIERS: dict[str, float] = {'low': 0.5, 'medium': 1.0, 'high': 2.0}
    return _SEVERITY_MULTIPLIERS.get(severity, _SEVERITY_MULTIPLIERS['medium'])

def _inject_anomalies(X: np.ndarray, anomaly_indices: np.ndarray, anomaly_type: str, severity_multiplier: float, rng: np.random.RandomState, n_channels: int, channel_stds: np.ndarray) -> np.ndarray:
    """Injects anomalies of the specified type into the dataset.

    Args:
        X: The data array to modify in-place conceptually.
        anomaly_indices: Indices of anomalous samples.
        anomaly_type: Type of anomaly to inject.
        severity_multiplier: Magnitude scaling factor.
        rng: Random state for reproducibility.
        n_channels: Number of channels.
        channel_stds: Per-channel standard deviations for scaling.

    Returns:
        Modified data array with anomalies injected.
    """
    X = X.copy()
    n_anomalies = len(anomaly_indices)
    if anomaly_type == 'amplitude_spike':
        X = _inject_amplitude_spike(X, anomaly_indices, severity_multiplier, rng, n_channels, channel_stds)
    elif anomaly_type == 'drift':
        X = _inject_drift(X, anomaly_indices, severity_multiplier, rng, n_channels, channel_stds)
    elif anomaly_type == 'correlation_break':
        X = _inject_correlation_break(X, anomaly_indices, severity_multiplier, rng, n_channels, channel_stds)
    elif anomaly_type == 'impulsive_noise':
        X = _inject_impulsive_noise(X, anomaly_indices, severity_multiplier, rng, n_channels, channel_stds)
    else:
        X = _inject_amplitude_spike(X, anomaly_indices, severity_multiplier, rng, n_channels, channel_stds)
    return X

def _inject_amplitude_spike(X: np.ndarray, anomaly_indices: np.ndarray, severity_multiplier: float, rng: np.random.RandomState, n_channels: int, channel_stds: np.ndarray) -> np.ndarray:
    """Injects amplitude spike anomalies (sudden large deviations in one or more channels)."""
    _SPIKE_MAGNITUDE_RANGE: tuple[float, float] = (3.0, 6.0)
    n_anomalies = len(anomaly_indices)
    n_affected = rng.randint(1, n_channels + 1, size=n_anomalies)
    for i, (idx, n_aff) in enumerate(zip(anomaly_indices, n_affected)):
        affected_channels = rng.choice(n_channels, size=int(n_aff), replace=False)
        for ch in affected_channels:
            direction = rng.choice([-1, 1])
            magnitude = rng.uniform(_SPIKE_MAGNITUDE_RANGE[0], _SPIKE_MAGNITUDE_RANGE[1]) * channel_stds[ch] * severity_multiplier
            X[idx, ch] += direction * magnitude
    return X

def _inject_drift(X: np.ndarray, anomaly_indices: np.ndarray, severity_multiplier: float, rng: np.random.RandomState, n_channels: int, channel_stds: np.ndarray) -> np.ndarray:
    """Injects gradual ramp-like drift anomalies affecting contiguous temporal blocks.

    The drift is applied over contiguous windows of samples (temporal drift segments)
    rather than scattered individual points, reflecting a realistic gradual shift
    in the physiological signal timeline.
    """
    _DRIFT_MAGNITUDE_RANGE: tuple[float, float] = (2.0, 5.0)
    n_anomalies = len(anomaly_indices)
    if n_anomalies == 0:
        return X
    drift_channels = rng.choice(n_channels, size=min(2, n_channels), replace=False)
    segments: list[tuple[int, int]] = []
    seg_start = int(anomaly_indices[0])
    seg_end = int(anomaly_indices[0])
    for i in range(1, n_anomalies):
        idx = int(anomaly_indices[i])
        if idx == seg_end + 1:
            seg_end = idx
        else:
            segments.append((seg_start, seg_end))
            seg_start = idx
            seg_end = idx
    segments.append((seg_start, seg_end))
    for ch in drift_channels:
        base_magnitude = rng.uniform(_DRIFT_MAGNITUDE_RANGE[0], _DRIFT_MAGNITUDE_RANGE[1]) * channel_stds[ch] * severity_multiplier
        direction = rng.choice([-1, 1])
        for seg_start, seg_end in segments:
            seg_len = seg_end - seg_start + 1
            ramp = np.linspace(0, 1, seg_len)
            indices = np.arange(seg_start, seg_end + 1)
            X[indices, ch] += direction * base_magnitude * ramp
    return X

def _inject_correlation_break(X: np.ndarray, anomaly_indices: np.ndarray, severity_multiplier: float, rng: np.random.RandomState, n_channels: int, channel_stds: np.ndarray) -> np.ndarray:
    """Injects correlation-breaking anomalies by disrupting inter-channel correlations."""
    n_anomalies = len(anomaly_indices)
    if n_channels < 2:
        return X
    for idx in anomaly_indices:
        perm = rng.permutation(n_channels)
        original_values = X[idx, :].copy()
        X[idx, perm] = original_values
        direction = rng.randn(n_channels)
        direction = direction / np.linalg.norm(direction)
        perturbation = direction * np.dot(rng.randn(n_channels), direction) * channel_stds * severity_multiplier * 1.5
        X[idx, :] += perturbation
    return X

def _inject_impulsive_noise(X: np.ndarray, anomaly_indices: np.ndarray, severity_multiplier: float, rng: np.random.RandomState, n_channels: int, channel_stds: np.ndarray) -> np.ndarray:
    """Injects short-duration high-amplitude impulsive noise bursts."""
    _IMPULSIVE_NOISE_SCALE: float = 0.5
    _IMPULSE_CLAMP_MAX: float = 8.0
    n_anomalies = len(anomaly_indices)
    for idx in anomaly_indices:
        n_affected = rng.randint(1, n_channels + 1)
        affected_channels = rng.choice(n_channels, size=n_affected, replace=False)
        for ch in affected_channels:
            impulse = rng.standard_cauchy() * channel_stds[ch] * severity_multiplier * _IMPULSIVE_NOISE_SCALE
            max_impulse = _IMPULSE_CLAMP_MAX * channel_stds[ch] * severity_multiplier
            impulse = np.clip(impulse, -max_impulse, max_impulse)
            X[idx, ch] += impulse
    return X
