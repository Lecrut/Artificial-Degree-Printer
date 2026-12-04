"""Generates synthetic multi-channel physiological time series with injected anomalies of known locations."""

import numpy as np

from academic_blueprint.parameters import ANOMALY_MAGNITUDE, N_ANOMALIES, N_CHANNELS, N_SAMPLES

_SIG_FREQUENCY_BASE: float = 0.1
_SIG_FREQUENCY_STEP: float = 0.05
_SIG_AMPLITUDE_BASE: float = 1.0
_SIG_AMPLITUDE_STEP: float = 0.1
_NOISE_STD: float = 0.1
_ANOMALY_NOISE_STD: float = 1.0


def generate_data(seed: int) -> tuple:
    """Generates a synthetic multi-channel physiological dataset with injected anomalies.

    Args:
        seed: The random seed for reproducibility.

    Returns:
        A tuple containing the data and ground truth labels.
    """
    rng = np.random.default_rng(seed)

    t = np.arange(N_SAMPLES)
    data_matrix = np.zeros((N_SAMPLES, N_CHANNELS), dtype=np.float64)

    for channel_idx in range(N_CHANNELS):
        frequency = _SIG_FREQUENCY_BASE + _SIG_FREQUENCY_STEP * channel_idx
        phase = rng.uniform(0.0, 2.0 * np.pi)
        amplitude = _SIG_AMPLITUDE_BASE + _SIG_AMPLITUDE_STEP * channel_idx
        data_matrix[:, channel_idx] = amplitude * np.sin(2.0 * np.pi * frequency * t + phase)
        data_matrix[:, channel_idx] += rng.normal(0.0, _NOISE_STD, size=N_SAMPLES)

    ground_truth_matrix = np.zeros((N_SAMPLES, N_CHANNELS), dtype=int)
    anomaly_indices = rng.choice(N_SAMPLES, size=N_ANOMALIES, replace=False)

    for index in anomaly_indices:
        n_anomalous_channels = rng.integers(1, N_CHANNELS + 1)
        anomalous_channel_indices = rng.choice(N_CHANNELS, size=n_anomalous_channels, replace=False)

        for channel_idx in anomalous_channel_indices:
            sign = rng.choice([-1, 1])
            noise = rng.normal(0.0, _ANOMALY_NOISE_STD)
            data_matrix[index, channel_idx] += sign * ANOMALY_MAGNITUDE + noise
            ground_truth_matrix[index, channel_idx] = 1

    return data_matrix.tolist(), ground_truth_matrix.tolist()
