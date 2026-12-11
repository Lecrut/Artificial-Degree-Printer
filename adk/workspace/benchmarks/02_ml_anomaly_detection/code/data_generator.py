"""Generates synthetic multi-channel physiological telemetry data with configurable signal characteristics and injected anomalies of known type and location."""
from typing import Optional
import numpy as np

from parameters_module import (
    ANOMALY_AMPLITUDE_LOW,
    ANOMALY_AMPLITUDE_HIGH,
    MIN_ANOMALY_DURATION,
    ANOMALY_PLACEMENT_RETRY_FACTOR,
)

def generate_multichannel_signal(n_channels: int, n_samples: int, noise_level: float, freq_range: tuple[float, float], seed: int) -> tuple[list[np.ndarray], list[float]]:
    """Generates clean multi-channel physiological signals with additive Gaussian noise. Returns a tuple of two elements: (1) a list of n_channels numpy arrays of shape (n_samples,) each containing a band-limited synthetic physiological signal (sinusoidal components with frequencies drawn uniformly from [freq_range[0], freq_range[1]], channel-specific phase offsets, plus additive Gaussian noise scaled by noise_level), and (2) a list of n_channels floats representing the true fundamental frequency (Hz) used for each channel. Two calls with the same seed produce identical output. n_channels must be >= 1, n_samples >= 1, noise_level >= 0.0."""
    if n_channels < 1:
        raise ValueError('n_channels must be >= 1')
    if n_samples < 1:
        raise ValueError('n_samples must be >= 1')
    if noise_level < 0.0:
        raise ValueError('noise_level must be >= 0.0')
    rng = np.random.default_rng(seed)
    t = np.linspace(0.0, 1.0, n_samples, endpoint=False)
    signals: list[np.ndarray] = []
    fundamental_freqs: list[float] = []
    for _ in range(n_channels):
        fundamental = float(rng.uniform(freq_range[0], freq_range[1]))
        phase_offset = float(rng.uniform(0.0, 2.0 * np.pi))
        channel = fundamental * np.sin(2.0 * np.pi * fundamental * t + phase_offset)
        harmonic_count = int(rng.integers(2, 5))
        for k in range(2, harmonic_count + 1):
            harm_freq = fundamental * k
            if harm_freq > freq_range[1]:
                break
            harm_phase = float(rng.uniform(0.0, 2.0 * np.pi))
            harm_amp = 1.0 / k
            channel += harm_amp * np.sin(2.0 * np.pi * harm_freq * t + harm_phase)
        noise = noise_level * rng.standard_normal(n_samples)
        channel += noise
        signals.append(channel)
        fundamental_freqs.append(fundamental)
    return (signals, fundamental_freqs)

def inject_anomaly(signal: list[np.ndarray], anomaly_type: str, start: int, duration: int, amplitude: float, seed: Optional[int]=None) -> tuple[list[np.ndarray], dict]:
    """Injects a single anomaly into one randomly selected channel of the input signal.

    Returns a tuple of two elements:
    (1) a new list of n_channels numpy arrays where exactly one channel has the anomaly
        applied over the interval [start, start+duration);
    (2) a ground-truth dictionary with keys: 'channel', 'type', 'start', 'duration',
        'amplitude', 'end'.
    Does not modify the original signal list.
    """
    if start < 0:
        raise ValueError('start must be >= 0')
    if duration <= 0:
        raise ValueError('duration must be > 0')
    if not signal:
        raise ValueError('signal must not be empty')
    signal_length = len(signal[0])
    if start + duration > signal_length:
        raise ValueError('start + duration must not exceed signal length')
    rng = np.random.default_rng(seed)
    channel_idx = int(rng.integers(0, len(signal)))
    modified_signal = [ch.copy() for ch in signal]
    end = start + duration
    if anomaly_type == 'spike':
        modified_signal[channel_idx][start] += amplitude
    elif anomaly_type == 'drop':
        modified_signal[channel_idx][start:end] = 0.0
    elif anomaly_type == 'flatline':
        preceding_mean = float(np.mean(signal[channel_idx][:start])) if start > 0 else 0.0
        modified_signal[channel_idx][start:end] = preceding_mean
    elif anomaly_type == 'amplitude_shift':
        modified_signal[channel_idx][start:end] *= 1.0 + amplitude
    else:
        raise ValueError(f'Unknown anomaly type: {anomaly_type}')
    ground_truth: dict = {'channel': channel_idx, 'type': anomaly_type, 'start': start, 'duration': duration, 'amplitude': amplitude, 'end': end}
    return (modified_signal, ground_truth)

def generate_dataset(n_channels: int, n_samples: int, n_anomalies: int, anomaly_types: tuple[str, ...], noise_level: float, freq_range: tuple[float, float], seed: int) -> tuple[list[np.ndarray], list[dict]]:
    """Generates a complete synthetic dataset by creating a clean multi-channel signal and then injecting multiple anomalies at non-overlapping random positions. Returns a tuple of two elements: (1) the final signal as a list of n_channels numpy arrays of shape (n_samples,) with all anomalies applied, and (2) a list of n_anomalies ground-truth dicts (same schema as the second element of inject_anomaly), sorted by ascending start index. Anomalies are placed so that their intervals do not overlap; if n_anomalies anomalies cannot be placed without overlap within n_samples, fewer anomalies may be injected (the function adjusts silently). Two calls with the same seed produce identical signals and identical annotation lists."""
    rng = np.random.default_rng(seed)
    min_duration = MIN_ANOMALY_DURATION
    signals, _ = generate_multichannel_signal(n_channels, n_samples, noise_level, freq_range, seed)
    if n_anomalies <= 0 or n_samples < min_duration:
        return (signals, [])
    max_attempts = n_anomalies * ANOMALY_PLACEMENT_RETRY_FACTOR
    occupied: list[tuple[int, int]] = []
    annotations: list[dict] = []
    for _ in range(max_attempts):
        if len(annotations) >= n_anomalies:
            break
        duration = int(rng.integers(min_duration, max(min_duration + 1, n_samples // (n_anomalies + 1))))
        if duration >= n_samples:
            duration = min_duration
        if duration >= n_samples:
            break
        start = int(rng.integers(0, n_samples - duration + 1))
        end = start + duration
        overlap = False
        for occ_start, occ_end in occupied:
            if start < occ_end and end > occ_start:
                overlap = True
                break
        if overlap:
            continue
        anomaly_type = anomaly_types[int(rng.integers(0, len(anomaly_types)))]
        amplitude = float(rng.uniform(ANOMALY_AMPLITUDE_LOW, ANOMALY_AMPLITUDE_HIGH))
        anomaly_seed = int(rng.integers(0, 2 ** 31))
        signals, gt = inject_anomaly(signals, anomaly_type, start, duration, amplitude, seed=anomaly_seed)
        occupied.append((start, end))
        annotations.append(gt)
    annotations.sort(key=lambda d: d['start'])
    return (signals, annotations)
