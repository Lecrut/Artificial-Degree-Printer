"""Central configuration module holding all research parameters, experimental settings, and random seed management."""

RANDOM_SEEDS: list[int] = [42, 101, 256, 500, 777, 888, 999, 123, 456, 789, 111, 222, 333, 444, 555, 666, 770, 881, 992, 103]
NUM_REPETITIONS: int = 20
CHANNEL_COUNT: int = 10
SEQUENCE_LENGTH: int = 1000
NORMAL_MEAN: float = 0.0
NORMAL_STD: float = 1.0
NOISE_STD: float = 0.1
SUBSPACE_SIZE_RATIO: float = 0.5
NUM_EIGEN_DECOMPOSITIONS: int = 10
Z_THRESHOLD: float = 3.0
ANOMALY_RATE: float = 0.05
ANOMALY_MAGNITUDE: float = 5.0
