"""Central repository for all research parameters used across the project, including synthetic data settings, detector hyperparameters, experiment configuration, and evaluation thresholds."""
N_CHANNELS: int = 8
N_TIMESTEPS: int = 1000
N_ANOMALY_FRAC: float = 0.05
ANOMALY_TYPES: list[tuple[str, float]] = [('spike', 0.4), ('drift', 0.2), ('correlated', 0.4)]
CORRELATION_ANOMALY_RATIO: float = 0.4
ANOMALY_CHANNELS_PER_TYPE: int = 1
RANDOM_SUBSPACE_N_ESTIMATORS: int = 50
RANDOM_SUBSPACE_FRACTION: float = 0.3
LAG_WINDOW: int = 5
ZSCORE_THRESHOLD: float = 3.0
ROLLING_WINDOW: int = 50
N_REPETITIONS: int = 10
N_SEEDS: int = 5
SCORE_AGGREGATION_METHOD: str = 'mean'
DETECTION_THRESHOLD_PERCENTILE: float = 95.0
