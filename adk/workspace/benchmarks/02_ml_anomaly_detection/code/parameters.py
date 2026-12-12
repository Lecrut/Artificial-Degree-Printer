"""Hold every research parameter as named constants imported by all other modules."""

N_CHANNELS: int = 5
SIGNAL_LENGTH: int = 50
N_REPETITIONS: int = 3
N_SEEDS_PER_REPETITION: int = 2
N_SUBSPACES: int = 5
SUBSPACE_FRACTION: float = 0.6
ISOLATION_N_ESTIMATORS: int = 10
ANOMALY_PROPORTION: float = 0.1
N_TEST_SAMPLES: int = 50
Z_THRESHOLD: float = 3.0
CONTAMINATION_RATIOS: list = [0.05, 0.1, 0.2]
RANDOM_SEED_BASE: int = 42
CONFIDENCE_LEVEL: float = 0.95
ANOMALY_TYPES: list = ['point', 'contextual']
CHANNEL_NAMES: list = ['HR', 'SpO2', 'RR', 'Temperature', 'TAW']
SIGNAL_FREQ_HZ: float = 250.0
