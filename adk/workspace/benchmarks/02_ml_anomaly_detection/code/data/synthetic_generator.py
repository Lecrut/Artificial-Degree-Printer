"""Generates synthetic multi-channel physiological telemetry with ground-truth anomalies at known timestamps."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, N_TIMESTEPS, N_ANOMALIES

def generate_dataset(seed: int) -> dict:
    """Generates a synthetic dataset for anomaly detection experiments. Returns a dictionary with keys: 'signal' (numpy.ndarray of shape (N_TIMESTEPS, N_CHANNELS) containing multi-channel telemetry), 'ground_truth' (numpy.ndarray of shape (N_TIMESTEPS,) with 1.0 at anomaly timestamps and 0.0 elsewhere), and 'anomaly_timestamps' (list of int indices where anomalies are injected). Uses a fixed Gaussian noise model and sinusoidal physiological patterns. Anomalies are injected as amplitude spikes. The function is deterministic for a given seed."""
    rng = np.random.default_rng(seed)
    t = np.arange(N_TIMESTEPS, dtype=np.float64)
    base_frequency = 1.0 / 60.0
    signal = np.zeros((N_TIMESTEPS, N_CHANNELS), dtype=np.float64)
    for c in range(N_CHANNELS):
        freq = base_frequency * (1.0 + 0.1 * c)
        phase = rng.uniform(0.0, 2.0 * np.pi)
        amplitude = 1.0 + 0.2 * c
        signal[:, c] = amplitude * np.sin(2.0 * np.pi * freq * t + phase)
    noise_std = 0.05
    signal += rng.normal(0.0, noise_std, size=signal.shape)
    anomaly_timestamps = sorted(rng.choice(N_TIMESTEPS, size=N_ANOMALIES, replace=False).tolist())
    ground_truth = np.zeros(N_TIMESTEPS, dtype=np.float64)
    for ts in anomaly_timestamps:
        ground_truth[ts] = 1.0
    for ts in anomaly_timestamps:
        anomaly_channel = int(rng.integers(0, N_CHANNELS))
        spike_magnitude = 2.0 + 1.0 * c if False else 3.0 + 2.0 * rng.random()
        spike_sign = rng.choice([-1.0, 1.0])
        signal[ts, anomaly_channel] += spike_sign * spike_magnitude
    return {'signal': signal, 'ground_truth': ground_truth, 'anomaly_timestamps': anomaly_timestamps}
