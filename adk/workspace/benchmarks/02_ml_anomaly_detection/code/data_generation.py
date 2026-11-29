"""Generates synthetic multi-channel physiological telemetry data with injected anomalies for training and testing."""
import numpy as np
import parameters
from typing import Tuple


def generate_dataset(n_samples: int, n_channels: int) -> Tuple[np.ndarray, np.ndarray]:
    """Generates synthetic physiological data with injected anomalies using the random seeds and parameters defined in the `parameters` module. Returns a tuple `(X, y)` where `X` is a numpy array of shape `(n_samples, n_channels * seq_length)` containing the flattened telemetry signals (clean signal + Gaussian noise with std `NOISE_STD` + injected anomaly spikes of magnitude `ANOMALY_AMPLITUDE`). `y` is a 1D numpy array of shape `(n_samples,)` containing binary sample-level labels: `1.0` if any channel or time step in that sample was anomalous, `0.0` otherwise. Deterministic based on internal seeds."""
    rng: np.random.Generator = np.random.default_rng(parameters.RANDOM_SEEDS[0])
    seq_len: int = parameters.SEQ_LENGTH
    n_features: int = n_channels * seq_len
    noise_std: float = parameters.NOISE_STD
    anomaly_rate: float = parameters.ANOMALY_RATE
    anomaly_amp: float = parameters.ANOMALY_AMPLITUDE

    # Generate clean signal + noise
    X: np.ndarray = rng.normal(loc=0.0, scale=noise_std, size=(n_samples, n_features))

    # Initialize labels as normal (0)
    y: np.ndarray = np.zeros(n_samples, dtype=int)

    for i in range(n_samples):
        # Decide if this sample should contain anomalies
        if rng.random() < anomaly_rate:
            # Pick random flat indices to inject anomalies
            n_anomalies: int = max(1, int(n_features * parameters.ANOMALY_RATE))
            flat_indices: np.ndarray = rng.choice(n_features, size=n_anomalies, replace=False)
            signs: np.ndarray = rng.choice([-1.0, 1.0], size=n_anomalies)
            
            # Inject spikes
            X[i, flat_indices] += signs * anomaly_amp
            
            # Mark sample as anomalous
            y[i] = 1

    return X, y
