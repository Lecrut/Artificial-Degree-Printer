"""Generates synthetic multi-channel physiological telemetry data with injected anomalies of known locations and controllable magnitude."""
import numpy as np
from research_parameters import N_CHANNELS, N_SAMPLES, ANOMALY_FRACTION


def generate_data(seed: int, anomaly_magnitude: float) -> tuple:
    """Generates a synthetic telemetry dataset with injected anomalies. Returns a tuple (data, ground_truth) where data is a numpy array of shape (N_SAMPLES, N_CHANNELS) containing float values, and ground_truth is a boolean numpy array of shape (N_SAMPLES,) where True indicates an anomalous sample. The data consists of a multivariate Gaussian baseline (physiological normality) with anomalies injected at positions determined by ANOMALY_FRACTION. The anomaly_magnitude parameter controls the intensity of the injected anomalies. The random seed ensures reproducibility."""
    rng = np.random.default_rng(seed)
    
    # Simulate physiological baseline as a multivariate Gaussian
    mean = np.zeros(N_CHANNELS)
    cov = np.eye(N_CHANNELS)
    data = rng.multivariate_normal(mean, cov, size=N_SAMPLES)
    
    # Determine the number of anomalous samples
    n_anomalies = int(N_SAMPLES * ANOMALY_FRACTION)
    
    # Select random indices for anomalies
    anomaly_indices = rng.choice(N_SAMPLES, size=n_anomalies, replace=False)
    
    # Inject anomalies by scaling the values at the selected indices
    # We add a scaled normal distribution to represent the deviation from baseline
    noise = rng.normal(0, 1, size=(n_anomalies, N_CHANNELS))
    data[anomaly_indices] += noise * anomaly_magnitude
    
    # Create the ground truth mask
    ground_truth = np.zeros(N_SAMPLES, dtype=bool)
    ground_truth[anomaly_indices] = True
    
    return data, ground_truth
