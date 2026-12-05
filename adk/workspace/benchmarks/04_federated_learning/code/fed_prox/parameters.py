"""Defines all named research constants for data generation, model training, aggregation, adaptive mu scheduling, and experiment evaluation."""

N_CLIENTS: int = 10
N_ROUNDS: int = 50
N_REPETITIONS: int = 5
SEEDS: list[int] = [42, 123, 456, 789, 1000]
DIRECTIONS: int = 10
DIRECTIONS_BASE: list[int] = [0, 1, 2, 3, 4]
N_SAMPLES_PER_CLIENT: int = 100
DIM_FEATURES: int = 20
N_CLASSES: int = 5
LAMBDA_D: float = 0.5
LOCAL_EPOCHS: int = 5
BATCH_SIZE: int = 32
LEARNING_RATE: float = 0.01
MU_INITIAL: float = 0.1
MU_MIN: float = 0.0
MU_MAX: float = 1.0
MU_ADAPTIVE_COEF: float = 0.5
STRAGGLER_RATE: float = 0.2
AGGREGATION_THRESHOLD: float = 0.5
N_TEST_SAMPLES: int = 200
SEPARATION: float = 2.0
NOISE_SCALE: float = 0.1
CONVERGENCE_TAIL_FRACTION: float = 0.2
