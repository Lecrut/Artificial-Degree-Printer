"""Generates synthetic multi-channel physiological telemetry signals with injected anomalies of known positions."""
import numpy as np
import numpy.random
import parameters
BASELINE_DRIFT_RATE: float = 0.001
BASELINE_AMPLITUDE_RANGE: tuple[float, float] = (0.5, 2.0)
BASELINE_FREQUENCY_RANGE: tuple[float, float] = (0.01, 0.1)
BASELINE_PHASE_RANGE: tuple[float, float] = (0.0, 6.283185307179586)
CHANNEL_CORRELATION_RANGE: tuple[float, float] = (0.3, 0.8)
NOISE_STD_FRACTION: float = 0.1

def generate_dataset(seed: int) -> tuple:
    """Generates one synthetic multi-channel physiological telemetry dataset with injected anomalies at known positions.

    Returns a 2-tuple (signals, ground_truth) where signals is a numpy
    float64 array of shape (N_SIGNALS_PER_DATASET, N_CHANNELS, N_SIGNAL_LENGTH)
    and ground_truth is a numpy int32 array of shape
    (N_SIGNALS_PER_DATASET, N_SIGNAL_LENGTH) with 1 at anomalous positions.
    """
    from parameters import N_SIGNALS_PER_DATASET, N_CHANNELS, N_SIGNAL_LENGTH, ANOMALY_PROPORTION, ANOMALY_TYPES, NOISE_STD_FLOOR, BASELINE_DRIFT_RATE, NOISE_STD_FRACTION
    rng = np.random.default_rng(seed)
    n_signals = N_SIGNALS_PER_DATASET
    n_channels = N_CHANNELS
    n_steps = N_SIGNAL_LENGTH
    amplitudes = rng.uniform(BASELINE_AMPLITUDE_RANGE[0], BASELINE_AMPLITUDE_RANGE[1], size=(n_signals, n_channels))
    frequencies = rng.uniform(BASELINE_FREQUENCY_RANGE[0], BASELINE_FREQUENCY_RANGE[1], size=(n_signals, n_channels))
    phases = rng.uniform(BASELINE_PHASE_RANGE[0], BASELINE_PHASE_RANGE[1], size=(n_signals, n_channels))
    correlations = rng.uniform(CHANNEL_CORRELATION_RANGE[0], CHANNEL_CORRELATION_RANGE[1], size=n_signals)
    drifts = rng.uniform(-BASELINE_DRIFT_RATE, BASELINE_DRIFT_RATE, size=(n_signals, n_channels))
    signals = np.zeros((n_signals, n_channels, n_steps), dtype=np.float64)
    ground_truth = np.zeros((n_signals, n_steps), dtype=np.int32)
    t = np.arange(n_steps, dtype=np.float64)
    for i in range(n_signals):
        latent_freq = float(np.mean(frequencies[i]))
        latent_phase = float(np.mean(phases[i]))
        shared_component = np.sin(latent_freq * t + latent_phase)
        for ch in range(n_channels):
            channel_component = amplitudes[i, ch] * np.sin(frequencies[i, ch] * t + phases[i, ch])
            signals[i, ch, :] = correlations[i] * shared_component + (1.0 - correlations[i]) * channel_component
            signals[i, ch, :] += drifts[i, ch] * t
        signal_std = float(np.std(signals[i]))
        noise_std = max(NOISE_STD_FRACTION * signal_std, NOISE_STD_FLOOR)
        signals[i] += rng.normal(0.0, noise_std, size=(n_channels, n_steps))
        clean_signal = signals[i].copy()
        n_anomaly_steps = int(round(ANOMALY_PROPORTION * n_steps))
        anomaly_types = [ANOMALY_TYPES[int(rng.integers(len(ANOMALY_TYPES)))] for _ in range(n_anomaly_steps)]
        merged_mask = np.zeros(n_steps, dtype=np.int32)
        combined_signal = clean_signal.copy()
        for anomaly_type in anomaly_types:
            single_modified, single_mask = inject_anomaly(clean_signal, anomaly_type, rng)
            merged_mask = np.maximum(merged_mask, single_mask)
            combined_signal += single_modified - clean_signal
        signals[i] = combined_signal
        ground_truth[i] = merged_mask
    return (signals, ground_truth)

def inject_anomaly(signal: np.ndarray, anomaly_type: str, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Injects a single anomaly of the specified type into a multi-channel signal.

    Args:
        signal: float64 array of shape (N_CHANNELS, N_SIGNAL_LENGTH).
        anomaly_type: one of 'point', 'contextual', 'collective'.
        rng: Generator for all random choices (start position, duration, magnitudes).

    Returns:
        (modified_signal, anomaly_mask) where modified_signal is a new float64
        array and anomaly_mask is int32 of shape (N_SIGNAL_LENGTH,).
    """
    from parameters import ANOMALY_TYPES, POINT_ANOMALY_MAGNITUDE_RANGE, CONTEXTUAL_ANOMALY_SCALE_RANGE, CONTEXTUAL_ANOMALY_LENGTH_RANGE, COLLECTIVE_ANOMALY_MAGNITUDE_RANGE, COLLECTIVE_ANOMALY_LENGTH_RANGE
    if anomaly_type not in ANOMALY_TYPES:
        raise ValueError(f'Unknown anomaly_type {anomaly_type!r}; expected one of {ANOMALY_TYPES}')
    modified = signal.copy()
    _, n_length = signal.shape
    mask = np.zeros(n_length, dtype=np.int32)
    if anomaly_type == 'point':
        position = int(rng.integers(0, n_length))
        magnitude = float(rng.uniform(POINT_ANOMALY_MAGNITUDE_RANGE[0], POINT_ANOMALY_MAGNITUDE_RANGE[1]))
        modified[:, position] += magnitude
        mask[position] = 1
    elif anomaly_type == 'contextual':
        lo, hi = CONTEXTUAL_ANOMALY_LENGTH_RANGE
        duration = int(rng.integers(lo, hi + 1))
        duration = min(duration, n_length)
        start = int(rng.integers(0, max(1, n_length - duration + 1)))
        end = min(start + duration, n_length)
        scale_factor = float(rng.uniform(CONTEXTUAL_ANOMALY_SCALE_RANGE[0], CONTEXTUAL_ANOMALY_SCALE_RANGE[1]))
        segment = modified[:, start:end]
        seg_mean = float(np.mean(segment))
        modified[:, start:end] = seg_mean + (segment - seg_mean) * scale_factor
        mask[start:end] = 1
    elif anomaly_type == 'collective':
        lo, hi = COLLECTIVE_ANOMALY_LENGTH_RANGE
        duration = int(rng.integers(lo, hi + 1))
        duration = min(duration, n_length)
        start = int(rng.integers(0, max(1, n_length - duration + 1)))
        end = min(start + duration, n_length)
        magnitude = float(rng.uniform(COLLECTIVE_ANOMALY_MAGNITUDE_RANGE[0], COLLECTIVE_ANOMALY_MAGNITUDE_RANGE[1]))
        modified[:, start:end] += magnitude
        mask[start:end] = 1
    return (modified, mask)
