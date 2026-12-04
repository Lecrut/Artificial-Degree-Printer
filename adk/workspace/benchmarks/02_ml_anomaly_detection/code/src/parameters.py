"""Defines research parameters for data generation, detector hyperparameters, and experiment settings."""

N_SAMPLES: int = 2000
N_FEATURES: int = 10
ANOMALY_RATES: list = [0.01, 0.03, 0.05]
N_SUBSPACES: int = 20
SUBSPACE_DIMS: list = [3, 5, 7]
N_SEEDS: int = 5
N_REPETITIONS: int = 3
Z_THRESHOLD: float = 3.0
ENSEMBLE_QUANTILE: float = 0.9
FIGURE_SIZE: tuple = (12, 8)
FIGURE_DPI: int = 300
