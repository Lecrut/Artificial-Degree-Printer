"""Generates synthetic multi-channel physiological telemetry data with ground-truth anomaly labels."""
import numpy as np
from parameters import NOISE_STD, ANOMALY_DURATION, ANOMALY_MAGNITUDES

_ANOMALY_MAGNITUDE_SPREAD: float = 0.5
_MAX_SIGNAL_AMPLITUDE: float = 2.0
_MIN_OFFSET: float = -1.0
_MAX_OFFSET: float = 1.0


def generate_data(num_channels: int, num_samples: int, anomaly_rate: float, seed: int) -> tuple:
    """Generates a synthetic physiological dataset and its ground-truth labels.

    Args:
        num_channels: Number of channels in the telemetry.
        num_samples: Total number of samples in the time series.
        anomaly_rate: Proportion of samples to mark as anomalies.
        seed: Random seed for reproducibility.

    Returns:
        A tuple (X, y, true_anomalies):
        - X: numpy array of shape (num_samples, num_channels)
        - y: numpy array of shape (num_samples,) with labels 0 or 1
        - true_anomalies: numpy array of indices of the anomaly segments
    """
    rng = np.random.default_rng(seed)

    # 1. Generate normal physiological signals
    phase = rng.uniform(0, 2 * np.pi, size=num_channels)
    amplitude = rng.uniform(1.0, _MAX_SIGNAL_AMPLITUDE, size=num_channels)
    offset = rng.uniform(_MIN_OFFSET, _MAX_OFFSET, size=num_channels)
    
    t = np.arange(num_samples)
    base_signal = np.zeros((num_samples, num_channels))
    for i in range(num_channels):
        base_signal[:, i] = amplitude[i] * np.sin(t + phase[i]) + offset[i]
    
    # Add Gaussian noise
    noise = rng.normal(0, NOISE_STD, size=(num_samples, num_channels))
    X = base_signal + noise

    # 2. Inject anomalies
    num_anomalies = int(anomaly_rate * num_samples)
    if anomaly_rate > 0 and num_anomalies < ANOMALY_DURATION:
        num_anomalies = ANOMALY_DURATION
    
    y = np.zeros(num_samples, dtype=int)
    true_anomalies = np.array([], dtype=int)
    
    if num_anomalies > 0:
        num_segments = max(1, num_anomalies // ANOMALY_DURATION)
        
        max_start = num_samples - ANOMALY_DURATION
        if max_start > 0:
            starts = rng.choice(max_start + 1, size=num_segments, replace=False)
            
            for start in starts:
                end = min(start + ANOMALY_DURATION, num_samples)
                y[start:end] = 1
                
                # Use ANOMALY_MAGNITUDES to define the range for anomaly spikes
                mag_lower = min(ANOMALY_MAGNITUDES)
                mag_upper = max(ANOMALY_MAGNITUDES) * (1.0 + _ANOMALY_MAGNITUDE_SPREAD)
                
                anomaly_offset = rng.uniform(mag_lower, mag_upper, size=(end - start, num_channels))
                X[start:end] += anomaly_offset
                
                true_anomalies = np.concatenate([true_anomalies, np.arange(start, end)])
        else:
            y[:] = 1
            mag_lower = min(ANOMALY_MAGNITUDES)
            mag_upper = max(ANOMALY_MAGNITUDES) * (1.0 + _ANOMALY_MAGNITUDE_SPREAD)
            anomaly_offset = rng.uniform(mag_lower, mag_upper, size=(num_samples, num_channels))
            X[:] += anomaly_offset
            true_anomalies = np.arange(num_samples)

    true_anomalies = np.unique(true_anomalies)

    return X, y, true_anomalies
