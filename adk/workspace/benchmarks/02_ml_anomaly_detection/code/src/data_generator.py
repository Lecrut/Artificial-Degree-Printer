"""Generates synthetic multi-channel physiological telemetry with anomalies injected at known locations and corresponding ground-truth labels."""
import numpy as np
from academic_blueprint.parameters import N_CHANNELS, N_TIMESTEPS, N_SAMPLES, ANOMALY_RATIO

def generate_synthetic_data(seed: int) -> tuple[list[np.ndarray], list[np.ndarray]]:
    """Generates a single dataset of synthetic physiological telemetry and its ground-truth labels.

    Returns a tuple of two lists: the first is a list of length N_SAMPLES, where each element is a numpy array of shape (N_TIMESTEPS, N_CHANNELS) representing the telemetry for one patient; the second is a list of length N_SAMPLES, where each element is a numpy array of shape (N_TIMESTEPS,) with 1s marking anomalous timesteps and 0s marking normal ones. Two calls with the same seed return the same datasets.
    """
    rng = np.random.default_rng(seed)
    data_list: list[np.ndarray] = []
    labels_list: list[np.ndarray] = []
    for _ in range(N_SAMPLES):
        means = np.array([70.0, 120.0, 16.0])
        stds = np.array([10.0, 15.0, 3.0])
        trend = np.linspace(0, 2, N_TIMESTEPS)[:, np.newaxis]
        base_signals = means + rng.normal(0, stds, size=(N_TIMESTEPS, N_CHANNELS)) + trend * 0.5
        n_anomalies = int(round(N_TIMESTEPS * ANOMALY_RATIO))
        anomaly_indices = rng.choice(N_TIMESTEPS, size=n_anomalies, replace=False)
        anomaly_indices = np.sort(anomaly_indices)
        labels = np.zeros(N_TIMESTEPS, dtype=np.uint8)
        labels[anomaly_indices] = 1
        telemetry = base_signals.copy()
        for idx in anomaly_indices:
            direction = rng.choice([-1.0, 1.0], size=N_CHANNELS)
            magnitude = rng.uniform(2.0, 5.0, size=N_CHANNELS) * stds
            telemetry[idx, :] += direction * magnitude
        data_list.append(telemetry)
        labels_list.append(labels)
    return (data_list, labels_list)
