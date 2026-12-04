"""Defines all research parameters for data generation, detectors, and evaluation."""
N_SAMPLES: int = 200
N_CHANNELS: int = 10
N_ANOMALIES: int = 10
ANOMALY_MAGNITUDE: float = 5.0
N_ENSEMBLE_MEMBERS: int = 10
SUBSPACE_RATIO: float = 0.5
N_REPETITIONS: int = 5
SEEDS: list[int] = [0, 1, 2, 3, 4]
Z_THRESHOLD: float = 3.0
ENSEMBLE_THRESHOLD: int = 5
