"""Central repository of every research parameter, experimental factor level, smoke-test override and reproducibility constant used across the project."""
N_CHANNELS: int = 8
N_SAMPLES: int = 2000
N_ANOMALIES: int = 20
ANOMALY_TYPES: list[str] = ['spike', 'dropout', 'drift', 'level_shift']
RANDOM_SEEDS: list[int] = [42, 43, 44, 45, 46]
REPETITIONS: int = 5
SUBSPACE_FRACTION: float = 0.5
N_ESTIMATORS: int = 20
Z_SCORE_THRESHOLD: float = 3.0
ROLLING_WINDOW: int = 100
DETECTION_TOLERANCE: int = 5
SUBSPACE_FRACTION_LEVELS: list[float] = [0.125, 0.25, 0.5, 0.75, 1.0]
N_ANOMALIES_LEVELS: list[int] = [5, 20, 40]
SMOKE_OVERRIDES: dict[str, int] = {'N_SAMPLES': 200, 'N_ESTIMATORS': 5, 'N_ANOMALIES': 5, 'RANDOM_SEEDS': [42]}
