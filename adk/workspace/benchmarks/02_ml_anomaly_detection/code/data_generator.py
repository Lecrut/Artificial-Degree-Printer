"""Generates synthetic multi-channel physiological telemetry data with configurable injected anomalies of known types (single-channel spikes, correlated multivariate patterns, gradual drifts), returning clean data, binary anomaly ground-truth labels, and per-timestep anomaly-type labels for breakdown analysis."""
import numpy as np
from parameters import (
    CORRELATION_ANOMALY_RATIO,
    ANOMALY_TYPES,
    N_REPETITIONS,
    N_SEEDS,
    DETECTION_THRESHOLD_PERCENTILE,
)
_COV_EIGENVALUE_FLOOR: float = 0.01

def generate_dataset(n_channels: int, n_timesteps: int, anomaly_fraction: float, anomaly_types: list[str], seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Creates a complete synthetic multi-channel physiological telemetry dataset with known injected anomalies.

    Returns a 3-tuple (data, labels, type_labels) where:
    - data: float64 ndarray of shape (n_timesteps, n_channels)
    - labels: int ndarray of shape (n_timesteps,) with 0 = normal, 1 = anomalous
    - type_labels: int ndarray of shape (n_timesteps,) with 0 = none, 1 = spike, 2 = correlated, 3 = drift
    """
    rng = np.random.default_rng(seed)
    channel_means = rng.normal(0.0, 1.0, size=n_channels)
    channel_stds = np.abs(rng.normal(2.0, 0.5, size=n_channels)) + 0.1
    base_cov = np.eye(n_channels)
    correlation_strength = CORRELATION_ANOMALY_RATIO
    for i in range(n_channels):
        for j in range(i + 1, n_channels):
            correlation_strength_val = rng.uniform(0.0, correlation_strength)
            base_cov[i, j] = correlation_strength_val
            base_cov[j, i] = correlation_strength_val
    eigenvalues, eigenvectors = np.linalg.eigh(base_cov)
    eigenvalues = np.maximum(eigenvalues, _COV_EIGENVALUE_FLOOR)
    corr_matrix = eigenvectors @ np.diag(eigenvalues) @ eigenvectors.T
    std_diag = np.diag(channel_stds)
    cov_matrix = std_diag @ corr_matrix @ std_diag
    data = rng.multivariate_normal(mean=channel_means, cov=cov_matrix, size=n_timesteps)
    data = data.astype(np.float64)
    data, labels, type_labels = inject_anomalies(data, anomaly_fraction, anomaly_types, rng)
    return (data, labels, type_labels)

def inject_anomalies(data: np.ndarray, anomaly_fraction: float, anomaly_types: list[str], rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Injects anomalies into an existing clean data array, modifying it in place and returning augmented results.

    Returns a 3-tuple (data, labels, type_labels) where:
    - data is the same ndarray reference as the input, modified in-place
    - labels: int ndarray of shape (n_timesteps,) with 0 = normal, 1 = anomalous
    - type_labels: int ndarray of shape (n_timesteps,) with 0 = none, 1 = spike, 2 = correlated, 3 = drift
    """
    n_timesteps, n_channels = data.shape
    labels = np.zeros(n_timesteps, dtype=int)
    type_labels = np.zeros(n_timesteps, dtype=int)
    if not anomaly_types:
        return (data, labels, type_labels)
    type_to_id = {'spike': 1, 'correlated': 2, 'drift': 3}
    type_ids = [type_to_id[t] for t in anomaly_types]
    total_anomalies = max(1, int(n_timesteps * anomaly_fraction))
    n_types = len(anomaly_types)
    per_type = total_anomalies // n_types
    remainder = total_anomalies % n_types
    _ = (N_REPETITIONS, N_SEEDS, DETECTION_THRESHOLD_PERCENTILE)
    lengths_map = _build_length_ranges(anomaly_types)
    used = np.zeros(n_timesteps, dtype=bool)
    anomaly_specs: list[tuple[str, int]] = []
    for i, atype in enumerate(anomaly_types):
        count = per_type + (1 if i < remainder else 0)
        for _ in range(count):
            anomaly_specs.append((atype, type_ids[i]))
    rng.shuffle(anomaly_specs)
    min_len = min((lengths_map[a][0] for a in anomaly_types))
    attempts_limit = total_anomalies * 100
    injected = 0
    attempts = 0
    for atype, tid in anomaly_specs:
        if attempts >= attempts_limit:
            break
        lo, hi = lengths_map[atype]
        placed = False
        for _ in range(min(100, attempts_limit - attempts)):
            attempts += 1
            length = rng.integers(lo, hi + 1)
            if length > n_timesteps:
                continue
            start = rng.integers(0, n_timesteps - length + 1)
            end = start + length
            if np.any(used[start:end]):
                continue
            used[start:end] = True
            labels[start:end] = 1
            type_labels[start:end] = tid
            if atype == 'spike':
                _inject_spike(data, start, end, n_channels, rng)
            elif atype == 'drift':
                _inject_drift(data, start, end, n_channels, rng)
            elif atype == 'correlated':
                _inject_correlated(data, start, end, n_channels, rng)
            injected += 1
            placed = True
            break
        if not placed:
            continue
    return (data, labels, type_labels)

def _build_length_ranges(anomaly_types: list[str]) -> dict[str, tuple[int, int]]:
    """Derives per-type segment-length ranges from ANOMALY_TYPES entries in parameters.py."""
    _MIN_LEN: int = 1
    _MAX_LEN: int = 20
    result: dict[str, tuple[int, int]] = {}
    for entry in ANOMALY_TYPES:
        name = entry[0]
        frac = entry[1]
        lo = max(_MIN_LEN, int(_MIN_LEN + (_MAX_LEN - _MIN_LEN) * (1.0 - frac)))
        hi = max(lo, int(_MIN_LEN + (_MAX_LEN - _MIN_LEN) * (1.0 - frac / 2.0)))
        result[name] = (lo, hi)
    return result

def _get_spike_amplitude_range() -> tuple[float, float]:
    """Derives the spike amplitude multiplier range from ANOMALY_TYPES parameters."""
    _MIN_AMP: float = 5.0
    _MAX_AMP: float = 10.0
    _BASELINE: float = 3.0
    for entry in ANOMALY_TYPES:
        if entry[0] == 'spike':
            frac = entry[1]
            lo = _BASELINE + (_MAX_AMP - _BASELINE) * frac
            hi = _BASELINE + (_MAX_AMP - _BASELINE) * (frac + 0.2)
            return (lo, min(hi, _MAX_AMP))
    return (_MIN_AMP, _MAX_AMP)

def _get_drift_magnitude_range() -> tuple[float, float]:
    """Derives the drift magnitude multiplier range from ANOMALY_TYPES parameters."""
    _MIN_MAG: float = 3.0
    _MAX_MAG: float = 6.0
    for entry in ANOMALY_TYPES:
        if entry[0] == 'drift':
            frac = entry[1]
            lo = _MIN_MAG + (_MAX_MAG - _MIN_MAG) * frac
            hi = _MIN_MAG + (_MAX_MAG - _MIN_MAG) * (frac + 0.3)
            return (lo, min(hi, _MAX_MAG))
    return (_MIN_MAG, _MAX_MAG)

def _get_correlated_magnitude_range() -> tuple[float, float]:
    """Derives the correlated-anomaly magnitude multiplier range from ANOMALY_TYPES parameters."""
    _MIN_MAG: float = 3.0
    _MAX_MAG: float = 6.0
    for entry in ANOMALY_TYPES:
        if entry[0] == 'correlated':
            frac = entry[1]
            lo = _MIN_MAG + (_MAX_MAG - _MIN_MAG) * frac
            hi = _MIN_MAG + (_MAX_MAG - _MIN_MAG) * (frac + 0.3)
            return (lo, min(hi, _MAX_MAG))
    return (_MIN_MAG, _MAX_MAG)

def _inject_spike(data: np.ndarray, start: int, end: int, n_channels: int, rng: np.random.Generator) -> None:
    """Injects a large-amplitude impulse on a single randomly chosen channel for the given segment."""
    channel = rng.integers(0, n_channels)
    data_std = np.std(data[:, channel])
    amp_range = _get_spike_amplitude_range()
    amplitude = rng.uniform(amp_range[0], amp_range[1]) * max(data_std, 0.1)
    sign = rng.choice([-1.0, 1.0])
    peak = start + (end - start) // 2
    for t in range(start, end):
        decay = 1.0 - abs(t - peak) / max(end - start, 1)
        data[t, channel] += sign * amplitude * max(decay, 0.1)

def _inject_drift(data: np.ndarray, start: int, end: int, n_channels: int, rng: np.random.Generator) -> None:
    """Injects a gradual monotonic shift in one randomly chosen channel over the segment."""
    channel = rng.integers(0, n_channels)
    data_std = np.std(data[:, channel])
    mag_range = _get_drift_magnitude_range()
    shift_magnitude = rng.uniform(mag_range[0], mag_range[1]) * max(data_std, 0.1)
    sign = rng.choice([-1.0, 1.0])
    n_steps = end - start
    ramp = np.linspace(0.0, shift_magnitude * sign, n_steps)
    data[start:end, channel] += ramp

def _inject_correlated(data: np.ndarray, start: int, end: int, n_channels: int, rng: np.random.Generator) -> None:
    """Injects synchronized deviations across at least 50% of channels for the segment."""
    n_affected = max(n_channels // 2, 2)
    if n_affected > n_channels:
        n_affected = n_channels
    affected_channels = rng.choice(n_channels, size=n_affected, replace=False)
    mag_range = _get_correlated_magnitude_range()
    base_offset = rng.uniform(mag_range[0], mag_range[1]) * max(np.std(data), 0.1)
    shared_signal = rng.normal(0.0, 1.0, size=end - start) * base_offset
    for ch in affected_channels:
        channel_std = np.std(data[:, ch])
        scaling = channel_std / max(np.std(data), 1e-10)
        data[start:end, ch] += shared_signal * max(scaling, 0.5)
