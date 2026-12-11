"""Defines all research parameters as named module-level constants for the anomaly detection experiment, including data generation settings, detector hyperparameters, and evaluation configuration."""

N_CHANNELS: int = 4
N_SAMPLES: int = 1000
N_ANOMALIES: int = 5
ANOMALY_TYPES: tuple[str, ...] = ('spike', 'drop', 'flatline', 'amplitude_shift')
NOISE_LEVEL: float = 0.3
SIGNAL_FREQ_RANGE: tuple[float, float] = (0.5, 5.0)
RANDOM_SEED_BASE: int = 42
N_REPETITIONS: int = 10
Z_THRESHOLD: float = 3.0
N_ESTIMATORS_SUBSPACE: int = 50
SUBSPACE_DIM: int = 2
FOREST_CONTAMINATION: float = 0.05
N_SCORING_METRICS: int = 4
EXPERIMENT_SETTINGS: dict[str, int | float] = {'n_channels': N_CHANNELS, 'n_samples': N_SAMPLES, 'n_anomalies': N_ANOMALIES, 'noise_level': NOISE_LEVEL}
SUBSPACE_SCORE_PERCENTILE: float = 95.0
