"""Generate synthetic multi-channel physiological telemetry data with known anomaly positions using realistic signal models (sine waves, noise, trends) and inject anomalies of various types (point, contextual, collective)."""
import numpy as np
from typing import Any
N_ANOMALY_TYPES: int = 3
POINT_ANOMALY_MAGNITUDE_RANGE: tuple[float, float] = (3.0, 6.0)
CONTEXTUAL_ANOMALY_DURATION: int = 5
CONTEXTUAL_MEAN_SHIFT_RANGE: tuple[float, float] = (1.5, 3.0)
CONTEXTUAL_VARIANCE_INFLATION_RANGE: tuple[float, float] = (1.5, 3.0)
COLLECTIVE_ANOMALY_MIN_CHANNELS: int = 2
COLLECTIVE_ANOMALY_MAX_CHANNELS: int = 4
COLLECTIVE_ANOMALY_DURATION: int = 10
COLLECTIVE_ANOMALY_MAGNITUDE_RANGE: tuple[float, float] = (2.0, 4.0)

def generate_data(n_channels: int, n_samples: int, anomaly_ratio: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Generate a synthetic multi-channel physiological telemetry dataset with injected anomalies of known positions."""
    rng = np.random.default_rng(seed)
    data = np.empty((n_samples, n_channels), dtype=np.float64)
    for ch in range(n_channels):
        data[:, ch] = _generate_channel_signal(rng, n_samples, ch)
    ground_truth = np.zeros(n_samples, dtype=np.int32)
    if anomaly_ratio <= 0.0:
        return (data, ground_truth)
    n_anomalies = max(1, round(anomaly_ratio * n_samples))
    injectors = [_inject_point_anomaly, _inject_contextual_anomaly, _inject_collective_anomaly]
    for _ in range(n_anomalies):
        idx = int(rng.integers(0, N_ANOMALY_TYPES))
        data, ground_truth = injectors[idx](data, ground_truth, rng, n_channels, n_samples)
    return (data, ground_truth)

def _generate_channel_signal(rng: np.random.Generator, n_samples: int, channel_idx: int) -> np.ndarray:
    """Generate the anomaly-free baseline signal for a single channel."""
    t = np.arange(n_samples, dtype=np.float64)
    base_freq = 1.0 + channel_idx * 0.3
    n_sine_components = 2 if channel_idx % 2 == 0 else 3
    signal = np.zeros(n_samples, dtype=np.float64)
    for i in range(n_sine_components):
        freq_multiplier = 1.0 + i * 0.7
        freq = base_freq * freq_multiplier
        phase = rng.uniform(0, 2 * np.pi)
        amplitude = 1.0 / (i + 1)
        signal += amplitude * np.sin(2 * np.pi * freq * t / n_samples + phase)
    drift_rate = rng.uniform(-0.1, 0.1)
    signal += drift_rate * t / n_samples
    noise_std = rng.uniform(0.2, 0.5)
    signal += rng.normal(0, noise_std, n_samples)
    return signal

def _inject_point_anomaly(data: np.ndarray, ground_truth: np.ndarray, rng: np.random.Generator, n_channels: int, n_samples: int) -> tuple[np.ndarray, np.ndarray]:
    """Inject a single-sample spike anomaly on a random channel."""
    time_idx = int(rng.integers(0, n_samples))
    channel_idx = int(rng.integers(0, n_channels))
    channel_std = max(float(np.std(data[:, channel_idx])), 1e-08)
    magnitude_sign = 1.0 if rng.random() < 0.5 else -1.0
    magnitude = rng.uniform(*POINT_ANOMALY_MAGNITUDE_RANGE) * channel_std
    data[time_idx, channel_idx] += magnitude_sign * magnitude
    ground_truth[time_idx] = 1
    return (data, ground_truth)

def _inject_contextual_anomaly(data: np.ndarray, ground_truth: np.ndarray, rng: np.random.Generator, n_channels: int, n_samples: int) -> tuple[np.ndarray, np.ndarray]:
    """Inject a contiguous-segment contextual anomaly with inflated variance and upward mean shift."""
    max_start = max(0, n_samples - CONTEXTUAL_ANOMALY_DURATION)
    start_idx = int(rng.integers(0, max_start + 1))
    end_idx = min(start_idx + CONTEXTUAL_ANOMALY_DURATION, n_samples)
    channel_idx = int(rng.integers(0, n_channels))
    channel_std = max(float(np.std(data[:, channel_idx])), 1e-08)
    variance_inflation = rng.uniform(*CONTEXTUAL_VARIANCE_INFLATION_RANGE)
    segment_mean = np.mean(data[start_idx:end_idx, channel_idx])
    segment = data[start_idx:end_idx, channel_idx] - segment_mean
    data[start_idx:end_idx, channel_idx] = segment_mean + segment * variance_inflation
    mean_shift = rng.uniform(*CONTEXTUAL_MEAN_SHIFT_RANGE) * channel_std
    data[start_idx:end_idx, channel_idx] += mean_shift
    ground_truth[start_idx:end_idx] = 1
    return (data, ground_truth)

def _inject_collective_anomaly(data: np.ndarray, ground_truth: np.ndarray, rng: np.random.Generator, n_channels: int, n_samples: int) -> tuple[np.ndarray, np.ndarray]:
    """Inject a coordinated deviation across multiple channels over a contiguous segment."""
    max_start = max(0, n_samples - COLLECTIVE_ANOMALY_DURATION)
    start_idx = int(rng.integers(0, max_start + 1))
    end_idx = min(start_idx + COLLECTIVE_ANOMALY_DURATION, n_samples)
    max_ch = min(COLLECTIVE_ANOMALY_MAX_CHANNELS, n_channels)
    min_ch = min(COLLECTIVE_ANOMALY_MIN_CHANNELS, max_ch)
    n_channels_anomaly = int(rng.integers(min_ch, max_ch + 1))
    channel_indices = rng.choice(n_channels, size=n_channels_anomaly, replace=False)
    base_shift = rng.uniform(*COLLECTIVE_ANOMALY_MAGNITUDE_RANGE) * (1.0 if rng.random() < 0.5 else -1.0)
    for ch in channel_indices:
        channel_idx = int(ch)
        channel_std = max(float(np.std(data[:, channel_idx])), 1e-08)
        channel_shift = base_shift * channel_std
        data[start_idx:end_idx, channel_idx] += channel_shift
    ground_truth[start_idx:end_idx] = 1
    return (data, ground_truth)
