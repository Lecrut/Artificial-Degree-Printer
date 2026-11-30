"""Defines the research parameters and experimental hyperparameters for the robust anomaly detection study."""

N_CHANNELS: int = 10
N_SAMPLES: int = 500
ANOMALY_FRACTION: float = 0.05
N_ENSEMBLE_MEMBERS: int = 10
SUBSPACE_FRACTION: float = 0.5
N_RUNS: int = 5
SEED: int = 42
Z_THRESHOLD: float = 2.0
ANOMALY_MAGNITUDES: list[float] = [1.5, 2.0, 2.5, 3.0, 3.5, 4.0]
