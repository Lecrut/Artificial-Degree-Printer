"""Generates synthetic multi-channel physiological telemetry with per-timestep anomaly labels and known anomaly locations for anomaly detection experiments."""
import numpy as np

ANOMALY_TYPES: list[str] = ['point', 'drift', 'correlation']

_NORMAL_MEAN_MIN: float = 50.0
_NORMAL_MEAN_MAX: float = 150.0
_NORMAL_STD_MIN: float = 5.0
_NORMAL_STD_MAX: float = 20.0
_NORMAL_CORR_OFFDIAG_BOUND: float = 0.1
_NORMAL_CORR_DIAG_BASE: float = 0.3
_NORMAL_CORR_EIGVAL_CLAMP: float = 1e-06

_POINT_ANOMALY_SIGMA_MIN: float = 3.0
_POINT_ANOMALY_SIGMA_MAX: float = 8.0

_DRIFT_MAGNITUDE_MIN: float = 2.0
_DRIFT_MAGNITUDE_MAX: float = 5.0

_CORRELATION_BLEND_WEIGHT_MIN: float = 0.5
_CORRELATION_BLEND_WEIGHT_MAX: float = 1.0
_CORRELATION_ANOMALY_SIGMA_MIN: float = 2.0
_CORRELATION_ANOMALY_SIGMA_MAX: float = 6.0


def generate_dataset(
    n_channels: int,
    n_time_steps: int,
    n_normal_samples: int,
    anomaly_ratio: float,
    anomaly_type: str,
    rng: np.random.Generator,
) -> tuple[list[tuple[float, ...]], list[int], list[tuple[int, ...]]]:
    """Generates synthetic multi-channel physiological telemetry with per-timestep anomaly labels.

    Args:
        n_channels: Number of physiological channels.
        n_time_steps: Number of time steps per sample.
        n_normal_samples: Number of normal baseline samples to generate.
        anomaly_ratio: Ratio of anomalous to normal samples.
        anomaly_type: One of 'point', 'drift', 'correlation'.
        rng: NumPy random generator for reproducibility.

    Returns:
        3-tuple of (data, labels, anomaly_locations):
        - data: list of tuples (n_channels,) flattened over all samples and timesteps.
        - labels: list of int (0 or 1) per timestep.
        - anomaly_locations: list of tuples of flat indices, one per anomalous sample.
    """
    if anomaly_type not in ANOMALY_TYPES:
        raise ValueError(f"anomaly_type must be one of {ANOMALY_TYPES}, got '{anomaly_type}'")
    if anomaly_type == 'correlation' and n_channels < 2:
        raise ValueError(
            f"anomaly_type 'correlation' requires at least 2 channels, but n_channels={n_channels}"
        )
    if n_normal_samples <= 0:
        raise ValueError(f"n_normal_samples must be a positive integer, got {n_normal_samples}")

    # --- Channel-level parameters ---
    channel_means = rng.uniform(_NORMAL_MEAN_MIN, _NORMAL_MEAN_MAX, size=n_channels)
    channel_stds = rng.uniform(_NORMAL_STD_MIN, _NORMAL_STD_MAX, size=n_channels)

    # --- Build valid inter-channel correlation matrix ---
    corr = np.full((n_channels, n_channels), _NORMAL_CORR_DIAG_BASE)
    off_diag = rng.uniform(
        -_NORMAL_CORR_OFFDIAG_BOUND,
        _NORMAL_CORR_OFFDIAG_BOUND,
        size=(n_channels, n_channels),
    )
    corr += off_diag
    np.fill_diagonal(corr, 1.0)
    # Clamp eigenvalues to ensure positive-definiteness
    eigvals, eigvecs = np.linalg.eigh(corr)
    eigvals = np.maximum(eigvals, _NORMAL_CORR_EIGVAL_CLAMP)
    corr = eigvecs @ np.diag(eigvals) @ eigvecs.T
    L = np.linalg.cholesky(corr)

    # --- Generate normal data: shape (n_normal_samples, n_channels, n_time_steps) ---
    normal_data = np.zeros((n_normal_samples, n_channels, n_time_steps), dtype=np.float64)
    for i in range(n_normal_samples):
        z = rng.standard_normal((n_channels, n_time_steps))
        correlated_z = L @ z
        for ch in range(n_channels):
            normal_data[i, ch, :] = (
                channel_means[ch] + channel_stds[ch] * correlated_z[ch, :]
            )

    # --- Determine number of anomalous samples ---
    if anomaly_ratio <= 0.0:
        n_anomalies = 0
    else:
        n_anomalies = int(n_normal_samples * anomaly_ratio / (1.0 + anomaly_ratio))
    n_total_samples = n_normal_samples + n_anomalies

    # --- Select anomaly positions within the total sample space ---
    anomaly_indices: np.ndarray
    if n_anomalies > 0:
        anomaly_indices = np.sort(
            rng.choice(n_total_samples, size=n_anomalies, replace=False)
        )
    else:
        anomaly_indices = np.array([], dtype=np.int64)

    # --- Place normal samples into the full data array ---
    full_data = np.zeros((n_total_samples, n_channels, n_time_steps), dtype=np.float64)
    anomaly_set: set[int] = set(anomaly_indices.tolist())
    sample_idx = 0
    for i in range(n_total_samples):
        if i not in anomaly_set:
            full_data[i] = normal_data[sample_idx]
            sample_idx += 1

    # --- Inject anomalies ---
    anomaly_locations: list[tuple[int, ...]] = []

    for idx in anomaly_indices:
        idx = int(idx)
        sample_offset = idx * n_time_steps

        if anomaly_type == 'point':
            t = int(rng.integers(0, n_time_steps))
            ch = int(rng.integers(0, n_channels))
            factor = rng.uniform(_POINT_ANOMALY_SIGMA_MIN, _POINT_ANOMALY_SIGMA_MAX)
            full_data[idx, ch, t] = (
                channel_means[ch] + channel_stds[ch] * factor * rng.standard_normal()
            )
            anomaly_locations.append((sample_offset + t,))

        elif anomaly_type == 'drift':
            ch = int(rng.integers(0, n_channels))
            start_t = int(rng.integers(0, n_time_steps))
            slope_mag = rng.uniform(_DRIFT_MAGNITUDE_MIN, _DRIFT_MAGNITUDE_MAX)
            sign = float(rng.choice([-1.0, 1.0]))
            steps = n_time_steps - start_t
            slope_per_step = sign * slope_mag * channel_stds[ch] / max(steps, 1)
            drift_values = slope_per_step * np.arange(steps)
            full_data[idx, ch, start_t:] += drift_values
            flat_indices = tuple(int(sample_offset + t) for t in range(start_t, n_time_steps))
            anomaly_locations.append(flat_indices)

        elif anomaly_type == 'correlation':
            ch_pair = rng.choice(n_channels, size=2, replace=False)
            ch1, ch2 = int(ch_pair[0]), int(ch_pair[1])
            start_t = int(rng.integers(0, n_time_steps))
            blend_weight = rng.uniform(
                _CORRELATION_BLEND_WEIGHT_MIN, _CORRELATION_BLEND_WEIGHT_MAX
            )
            sigma = rng.uniform(
                _CORRELATION_ANOMALY_SIGMA_MIN, _CORRELATION_ANOMALY_SIGMA_MAX
            )
            blended = (
                blend_weight * full_data[idx, ch1, start_t:]
                + (1.0 - blend_weight) * full_data[idx, ch2, start_t:]
            )
            deviation = sigma * channel_stds[ch1] * rng.standard_normal(
                n_time_steps - start_t
            )
            full_data[idx, ch1, start_t:] = blended + deviation
            flat_indices = tuple(int(sample_offset + t) for t in range(start_t, n_time_steps))
            anomaly_locations.append(flat_indices)

    # --- Reshape to flat observations (sample-major, timestep within sample) ---
    flat_arr = full_data.transpose(0, 2, 1).reshape(-1, n_channels)

    data: list[tuple[float, ...]] = [tuple(float(v) for v in row) for row in flat_arr]

    # --- Build per-timestep labels from anomaly_locations ---
    labels: list[int] = [0] * (n_total_samples * n_time_steps)
    for loc_tuple in anomaly_locations:
        for flat_idx in loc_tuple:
            labels[flat_idx] = 1

    return (data, labels, anomaly_locations)
