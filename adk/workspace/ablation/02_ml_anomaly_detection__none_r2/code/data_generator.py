"""Generates synthetic multi-channel physiological telemetry data with sinusoidal respiratory and cardiac components, a slow linear trend, and Gaussian noise, then injects configurable anomaly types on random channel subsets with known ground-truth labels."""
from typing import Any
import numpy as np
from parameters import ANOMALY_TYPES
DEFAULT_RESPIRATORY_FREQ: float = 0.3
DEFAULT_CARDIAC_FREQ: float = 1.2
DEFAULT_TREND_SLOPE_RANGE: float = 0.001
DEFAULT_NOISE_STD: float = 0.05
AMPLITUDE_SHIFT_MIN_SCALE: float = 2.0
AMPLITUDE_SHIFT_MAX_SCALE: float = 4.0
VARIANCE_CHANGE_MIN_SCALE: float = 3.0
VARIANCE_CHANGE_MAX_SCALE: float = 6.0
SIGNAL_DROPOUT_FRACTION: float = 0.5
ANOMALY_REGION_MIN_LENGTH: int = 10
ANOMALY_REGION_MAX_FRACTION: float = 0.15

def generate_dataset(seed: int, n_channels: int, baseline_length: int, anomaly_fraction: float, anomaly_types: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """Generates a synthetic multi-channel physiological telemetry dataset and returns a 2-tuple (data, labels)."""
    if not 0.0 <= anomaly_fraction <= 1.0:
        raise ValueError('anomaly_fraction must be in [0, 1]')
    if baseline_length < 1:
        raise ValueError('baseline_length must be >= 1')
    if n_channels < 1:
        raise ValueError('n_channels must be >= 1')
    rng = np.random.default_rng(seed)
    time_indices = np.arange(baseline_length)
    data = np.empty((baseline_length, n_channels), dtype=np.float64)
    clean_signals = np.empty((baseline_length, n_channels), dtype=np.float64)
    noise_stds = np.empty(n_channels, dtype=np.float64)
    for ch in range(n_channels):
        phase_resp = rng.uniform(0.0, 2.0 * np.pi)
        phase_card = rng.uniform(0.0, 2.0 * np.pi)
        resp = np.sin(2.0 * np.pi * DEFAULT_RESPIRATORY_FREQ * time_indices + phase_resp)
        card = np.sin(2.0 * np.pi * DEFAULT_CARDIAC_FREQ * time_indices + phase_card)
        slope = rng.uniform(-DEFAULT_TREND_SLOPE_RANGE, DEFAULT_TREND_SLOPE_RANGE)
        trend = slope * time_indices
        clean_signals[:, ch] = resp + card + trend
        noise_stds[ch] = rng.uniform(0.0, DEFAULT_NOISE_STD)
        noise = rng.normal(0.0, noise_stds[ch], size=baseline_length)
        data[:, ch] = clean_signals[:, ch] + noise
    labels = np.zeros(baseline_length, dtype=int)
    if anomaly_fraction > 0.0 and anomaly_types:
        n_anomaly_channels = max(1, int(round(n_channels * anomaly_fraction)))
        anomaly_channels = rng.choice(n_channels, size=n_anomaly_channels, replace=False)
        max_segment_length = int(baseline_length * ANOMALY_REGION_MAX_FRACTION)
        for ch in anomaly_channels:
            for anomaly_type in anomaly_types:
                seg_min = ANOMALY_REGION_MIN_LENGTH
                seg_max = max(seg_min, max_segment_length)
                seg_length = rng.integers(seg_min, seg_max + 1)
                seg_start = rng.integers(0, baseline_length - seg_length + 1)
                seg_end = seg_start + seg_length
                if anomaly_type == 'amplitude_shift':
                    scale = rng.uniform(AMPLITUDE_SHIFT_MIN_SCALE, AMPLITUDE_SHIFT_MAX_SCALE)
                    data[seg_start:seg_end, ch] = clean_signals[seg_start:seg_end, ch] * scale + rng.normal(0.0, noise_stds[ch], size=seg_length)
                elif anomaly_type == 'variance_change':
                    scale = rng.uniform(VARIANCE_CHANGE_MIN_SCALE, VARIANCE_CHANGE_MAX_SCALE)
                    new_noise = rng.normal(0.0, noise_stds[ch] * scale, size=seg_length)
                    data[seg_start:seg_end, ch] = new_noise
                elif anomaly_type == 'signal_dropout':
                    data[seg_start:seg_end, ch] = 0.0
                labels[seg_start:seg_end] = 1
    return (data, labels)
