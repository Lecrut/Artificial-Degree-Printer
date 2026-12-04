"""Generates synthetic multi-channel physiological telemetry datasets with injected anomalies at known positions for detection experiments."""
import numpy as np
from src.parameters import N_SAMPLES, N_FEATURES, ANOMALY_RATES
_MEAN_SCALE: float = 2.0
_STD_LOW: float = 0.5
_STD_HIGH: float = 2.0
_ANOMALY_MAG_LOW: float = 5.0
_ANOMALY_MAG_HIGH: float = 10.0
_N_ANOM_FEATURES_LOW: int = 2
_N_ANOM_FEATURES_HIGH: int = 3
_EPS: float = 1e-10

def generate_telemetry(n_samples: int, n_features: int, anomaly_rate: float, seed: int) -> tuple:
    """Generates synthetic multi-channel physiological telemetry data with injected sparse anomalies.

    Returns a tuple (X, y) where X is a numpy array of shape (n_samples, n_features) containing the telemetry data,
    and y is a numpy array of shape (n_samples,) containing binary ground truth labels (0 for normal, 1 for anomaly).

    Anomalies are injected as local, sparse perturbations affecting only a random subset of features (channels) per sample.
    This structure challenges univariate baselines and allows ensemble methods to demonstrate superior detection performance.
    """
    rng = np.random.default_rng(seed)
    means = rng.normal(loc=0.0, scale=_MEAN_SCALE, size=n_features)
    stds = rng.uniform(low=_STD_LOW, high=_STD_HIGH, size=n_features)
    random_matrix = rng.normal(size=(n_features, n_features))
    cov_matrix = random_matrix @ random_matrix.T
    cov_matrix += np.eye(n_features) * _EPS
    X = rng.multivariate_normal(mean=means, cov=cov_matrix, size=n_samples)
    n_anomalies = int(n_samples * anomaly_rate)
    y = np.zeros(n_samples, dtype=np.int64)
    if n_anomalies > 0:
        anomaly_indices = rng.choice(n_samples, size=n_anomalies, replace=False)
        y[anomaly_indices] = 1
        for idx in anomaly_indices:
            n_features_to_perturb = rng.integers(_N_ANOM_FEATURES_LOW, _N_ANOM_FEATURES_HIGH + 1)
            perturbed_features = rng.choice(n_features, size=n_features_to_perturb, replace=False)
            for feature_idx in perturbed_features:
                shift_magnitude = rng.uniform(low=_ANOMALY_MAG_LOW, high=_ANOMALY_MAG_HIGH)
                shift_sign = rng.choice([-1.0, 1.0])
                X[idx, feature_idx] += shift_sign * shift_magnitude
    return (X, y)
