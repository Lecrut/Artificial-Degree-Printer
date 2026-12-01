"""Defines the core research parameters and technical constants for the physiological telemetry anomaly detection experiment."""
N_CHANNELS: int = 5
N_TIMESTEPS: int = 100
N_REPETITIONS: int = 5
SEEDS: list[int] = [42, 101, 202, 303, 404]
ENSEMBLE_SIZE: int = 10
N_SUBSPACES: int = 3
ANOMALY_RATE: float = 0.05
Z_THRESHOLD: float = 3.0
VOTE_RATIO: float = 0.5
SUBSPACE_SIZE: int = 2
FIGURE_SIZE: tuple[int, int] = (10, 6)
FIGURE_DPI: int = 150
