"""Generates synthetic multi-channel physiological telemetry with injected anomalies and ground truth labels."""
import numpy as np
import research_parameters as rp

_HR_MEAN: float = 70.0
_HR_STD: float = 5.0
_SPO2_MEAN: float = 98.0
_SPO2_STD: float = 0.5
_RR_MEAN: float = 12.0
_RR_STD: float = 2.0
_N_CYCLES: int = 3
_TIME_SCALE: float = 10.0
_SMOOTH_AMP: float = 0.2
_FREQ_STEP: float = 0.2
_ANOM_THRESHOLD: float = 0.5


def generate_data(n_samples: int, n_channels: int, n_anomalies: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Generates a synthetic multi-channel physiological time series with injected anomalies.

    Args:
        n_samples: Number of time steps in the generated sequence.
        n_channels: Number of features (channels) per time step.
        n_anomalies: Number of anomalies to inject into the data.
        seed: Random seed used for generating the baseline signal, noise, and anomaly positions.

    Returns:
        A tuple containing:
        1. X: A numpy array of shape (n_samples, n_channels) containing the feature matrix. Values represent the physiological signal levels.
        2. y_true: A numpy array of shape (n_samples,) of type int, containing the ground truth labels (1 for anomalies, 0 for normal).
        3. anomaly_indices: A numpy array of shape (n_anomalies,) of type int, containing the unique integer indices of the injected anomalies.

    The function generates a smooth baseline signal for each channel (mimicking HR, SpO2, RR) and adds Gaussian noise with standard deviation rp.NOISE_SIGMA. Anomalies are injected as deviations at random time steps, with magnitudes drawn uniformly between rp.ANOMALY_SIGMA_MIN and rp.ANOMALY_SIGMA_MAX times the noise sigma. The same seed guarantees reproducible output.
    """
    means = np.array([_HR_MEAN, _SPO2_MEAN, _RR_MEAN])
    stds = np.array([_HR_STD, _SPO2_STD, _RR_STD])
    rng = np.random.default_rng(seed)
    
    t = np.linspace(0.0, _TIME_SCALE, n_samples, dtype=np.float64)
    X = np.zeros((n_samples, n_channels), dtype=np.float64)
    
    for c in range(n_channels):
        base_mean = means[c % _N_CYCLES]
        base_std = stds[c % _N_CYCLES]
        freq = _SMOOTH_AMP + _FREQ_STEP * c
        phase = rng.uniform(0.0, 2.0 * np.pi)
        smooth = np.sin(freq * t + phase) * _SMOOTH_AMP
        noise = rng.normal(0.0, 1.0, size=n_samples)
        X[:, c] = base_mean + smooth * base_std + noise * rp.NOISE_SIGMA

    y_true = np.zeros(n_samples, dtype=np.int64)
    n_anomalies = min(n_anomalies, n_samples)
    
    if n_anomalies > 0:
        anomaly_indices = rng.choice(n_samples, size=n_anomalies, replace=False)
        y_true[anomaly_indices] = 1
        
        for idx in anomaly_indices:
            n_affected = rng.integers(1, n_channels + 1)
            affected_channels = rng.choice(n_channels, size=n_affected, replace=False)
            
            for c in affected_channels:
                base_std = stds[c % _N_CYCLES]
                sigma_multiplier = rng.uniform(rp.ANOMALY_SIGMA_MIN, rp.ANOMALY_SIGMA_MAX)
                magnitude = sigma_multiplier * rp.NOISE_SIGMA
                direction = 1.0 if rng.random() > _ANOM_THRESHOLD else -1.0
                X[idx, c] += direction * magnitude
    else:
        anomaly_indices = np.empty(0, dtype=np.int64)

    return (X, y_true, anomaly_indices)
