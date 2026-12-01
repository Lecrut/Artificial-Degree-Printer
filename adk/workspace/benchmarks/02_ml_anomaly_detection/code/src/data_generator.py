"""Generates synthetic multi-channel physiological telemetry signals with injected anomalies for benchmarking."""
import numpy as np
from src.parameters import N_CHANNELS, N_TIMESTEPS, ANOMALY_RATE

_BASE_MEANS: np.ndarray = np.array([80.0, 75.0, 12.0, 95.0, 1.0])
_BASE_STD: np.ndarray = np.array([5.0, 8.0, 2.0, 2.5, 0.05])
_ANOMALY_AMPLITUDE: np.ndarray = np.array([40.0, 30.0, 8.0, 15.0, 0.5])
_INTENSITY_MIN: float = 0.5
_INTENSITY_MAX: float = 1.5

def generate_telemetry(seed: int) -> tuple[list[list[float]], list[int]]:
    """Generates synthetic physiological telemetry data with injected anomalies.

    Returns a tuple containing:
    1. A list of N_TIMESTEPS inner lists, each with N_CHANNELS float values.
    2. A list of N_TIMESTEPS integers (0 for normal, 1 for anomaly).

    Deterministic generation is ensured via the provided seed.
    """
    rng = np.random.default_rng(seed)
    
    # Generate baseline physiological signals with realistic physiological characteristics
    telemetry = rng.normal(loc=_BASE_MEANS, scale=_BASE_STD, size=(N_TIMESTEPS, N_CHANNELS))
    
    # Determine anomaly locations
    n_anomalies = int(N_TIMESTEPS * ANOMALY_RATE)
    anomaly_indices = rng.choice(N_TIMESTEPS, size=n_anomalies, replace=False)
    
    # Initialize labels
    labels = np.zeros(N_TIMESTEPS, dtype=int)
    
    # Inject anomalies with realistic amplitude shifts
    for idx in anomaly_indices:
        # Random direction (positive or negative shift)
        direction = rng.choice([-1.0, 1.0], size=N_CHANNELS)
        # Random intensity multiplier per channel to create diverse anomaly profiles
        intensity = rng.uniform(_INTENSITY_MIN, _INTENSITY_MAX, size=N_CHANNELS)
        
        # Apply anomaly as amplitude shift to the selected timestep
        telemetry[idx] += _ANOMALY_AMPLITUDE * direction * intensity
        labels[idx] = 1
    
    # Convert to lists
    telemetry_list = telemetry.tolist()
    labels_list = labels.tolist()
    
    return telemetry_list, labels_list
