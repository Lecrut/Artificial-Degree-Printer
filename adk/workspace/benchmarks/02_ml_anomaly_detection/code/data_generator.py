"""Generates synthetic multi-channel physiological telemetry signals and injects anomalies of various types with known ground-truth labels."""
import numpy as np
from parameters import Z_SCORE_THRESHOLD
N_CHANNELS_DEFAULT: int = 8
N_SAMPLES_DEFAULT: int = 2000
N_ANOMALIES_DEFAULT: int = 5
SIGNAL_BASE_MEAN: float = 0.0
SIGNAL_STD: float = 1.0
SPIKE_MAGNITUDE_RANGE: tuple[float, float] = (5.0, 10.0)
DROPOUT_MIN_DURATION: int = 3
DROPOUT_MAX_DURATION: int = 20
DRIFT_MAGNITUDE_RANGE: tuple[float, float] = (3.0, 8.0)
DRIFT_MIN_DURATION: int = 10
DRIFT_MAX_DURATION: int = 50
LEVEL_SHIFT_MAGNITUDE_RANGE: tuple[float, float] = (4.0, 9.0)
LEVEL_SHIFT_MIN_DURATION: int = 5
LEVEL_SHIFT_MAX_DURATION: int = 30
N_SAMPLES_MIN: int = 50
ANOMALY_LABEL_NORMAL: int = 0
ANOMALY_LABEL_ANOMALY: int = 1
_ANOMALY_CHANNEL_SCALING_LOW: float = 0.5
_ANOMALY_CHANNEL_SCALING_HIGH: float = 1.0

def generate_normal_signal(n_channels: int=N_CHANNELS_DEFAULT, n_samples: int=N_SAMPLES_DEFAULT, seed: int=0) -> tuple[np.ndarray, np.ndarray]:
    """Generates a synthetic multi-channel physiological telemetry signal composed of smooth sinusoidal components plus Gaussian noise.

    Returns a tuple (signal, labels) where signal has shape (n_channels, n_samples) and
    labels has shape (n_samples,) with all elements equal to ANOMALY_LABEL_NORMAL (0).
    """
    rng = np.random.default_rng(seed)
    signal = np.zeros((n_channels, n_samples), dtype=np.float64)
    for ch in range(n_channels):
        n_components = rng.integers(2, 4)
        ch_signal = np.full(n_samples, SIGNAL_BASE_MEAN, dtype=np.float64)
        for _ in range(n_components):
            freq = rng.uniform(0.005, 0.05)
            phase = rng.uniform(0, 2 * np.pi)
            amp = rng.uniform(0.5, 2.0)
            t = np.arange(n_samples, dtype=np.float64)
            ch_signal += amp * np.sin(2 * np.pi * freq * t + phase)
        ch_signal += rng.normal(0, SIGNAL_STD, n_samples)
        signal[ch] = ch_signal
    signal -= np.mean(signal, axis=1, keepdims=True)
    signal /= np.std(signal, axis=1, keepdims=True)
    labels = np.zeros(n_samples, dtype=np.int64) + ANOMALY_LABEL_NORMAL
    return (signal, labels)

def _get_duration(rng: np.random.Generator, anomaly_type: str) -> int:
    """Returns the duration (number of samples) for the given anomaly type."""
    if anomaly_type == 'spike':
        return 1
    if anomaly_type == 'dropout':
        return int(rng.integers(DROPOUT_MIN_DURATION, DROPOUT_MAX_DURATION + 1))
    if anomaly_type == 'drift':
        return int(rng.integers(DRIFT_MIN_DURATION, DRIFT_MAX_DURATION + 1))
    if anomaly_type == 'level_shift':
        return int(rng.integers(LEVEL_SHIFT_MIN_DURATION, LEVEL_SHIFT_MAX_DURATION + 1))
    raise ValueError(f'Unknown anomaly type: {anomaly_type}')

def _get_base_magnitude(rng: np.random.Generator, anomaly_type: str) -> float:
    """Returns the base magnitude for the given anomaly type, ensuring detectability."""
    if anomaly_type == 'spike':
        return float(rng.uniform(SPIKE_MAGNITUDE_RANGE[0], SPIKE_MAGNITUDE_RANGE[1]))
    if anomaly_type == 'drift':
        return float(rng.uniform(DRIFT_MAGNITUDE_RANGE[0], DRIFT_MAGNITUDE_RANGE[1]))
    if anomaly_type == 'level_shift':
        return float(rng.uniform(LEVEL_SHIFT_MAGNITUDE_RANGE[0], LEVEL_SHIFT_MAGNITUDE_RANGE[1]))
    if anomaly_type == 'dropout':
        return float(Z_SCORE_THRESHOLD * SIGNAL_STD * 4.0)
    raise ValueError(f'Unknown anomaly type: {anomaly_type}')

def _apply_anomaly_to_channel(channel: np.ndarray, start: int, duration: int, anomaly_type: str, channel_magnitude: float, rng: np.random.Generator) -> None:
    """Applies the specified anomaly transformation in-place to the given channel segment."""
    if anomaly_type == 'spike':
        spike_idx = start + int(rng.integers(0, duration))
        channel[spike_idx] += channel_magnitude
    elif anomaly_type == 'dropout':
        channel[start:start + duration] = 0.0
    elif anomaly_type == 'drift':
        ramp = np.linspace(0.0, channel_magnitude, duration, dtype=np.float64)
        channel[start:start + duration] += ramp
    elif anomaly_type == 'level_shift':
        channel[start:start + duration] += channel_magnitude
    else:
        raise ValueError(f'Unknown anomaly type: {anomaly_type}')

def inject_anomalies(signal: np.ndarray, anomaly_types: list[str], n_anomalies: int=N_ANOMALIES_DEFAULT, seed: int=0) -> tuple[np.ndarray, np.ndarray]:
    """Injects synthetic anomalies of various types into a multi-channel signal at random positions.

    Returns a tuple (modified_signal, labels) where modified_signal is a copy of the input
    with anomalies applied across all channels, and labels marks affected sample positions.
    Each anomaly is spread across ALL channels with per-channel magnitude scaling (uniform 0.5-1.0)
    so that majority-vote detectors can trigger.
    """
    n_channels, n_samples = signal.shape
    modified = signal.copy()
    labels = np.zeros(n_samples, dtype=np.int64) + ANOMALY_LABEL_NORMAL
    if not anomaly_types:
        return (modified, labels)
    rng = np.random.default_rng(seed)
    for _ in range(n_anomalies):
        anomaly_type = anomaly_types[rng.integers(len(anomaly_types))]
        duration = _get_duration(rng, anomaly_type)
        max_start = n_samples - duration
        if max_start <= 0:
            continue
        start = int(rng.integers(0, max_start + 1))
        base_magnitude = _get_base_magnitude(rng, anomaly_type)
        for ch in range(n_channels):
            scale = rng.uniform(_ANOMALY_CHANNEL_SCALING_LOW, _ANOMALY_CHANNEL_SCALING_HIGH)
            channel_mag = base_magnitude * scale
            _apply_anomaly_to_channel(modified[ch], start, duration, anomaly_type, channel_mag, rng)
        labels[start:start + duration] = ANOMALY_LABEL_ANOMALY
    return (modified, labels)
