"""Experiment configuration: all tunable constants for the federated learning simulation."""

N_CLIENTS: int = 10
DIRICHLET_ALPHAS: tuple[float, ...] = (0.1, 0.5, 1.0)
STRAGGLER_FRACTIONS: tuple[float, ...] = (0.0, 0.2)
N_ROUNDS: int = 50
N_REPETITIONS: int = 5
N_SEEDS: int = 3
FEDPROX_MU_VALUES: tuple[float, ...] = (0.0, 0.01, 0.1)
N_SAMPLES: int = 1000
N_FEATURES: int = 5
N_CLASSES: int = 3
CLASS_WEIGHTS: tuple[float, ...] = (0.2, 0.3, 0.5)
LOCAL_EPOCHS: int = 5
LOCAL_BATCH_SIZE: int = 32
LEARNING_RATE: float = 0.01
REGULARIZATION_C: float = 1.0
TEST_FRACTION: float = 0.2
RANDOM_SEED: int = 42
FRACTION_PARTICIPATE: float = 0.5
LOCAL_SOLVER: str = 'lbfgs'
ASYMPTOTIC_ACC_THRESHOLD: float = 0.85
ADAPTIVE_MU_MIN: float = 0.001
ADAPTIVE_MU_MAX: float = 0.1
ADAPTIVE_MU_ADAPTATION_RATE: float = 0.1
MAX_ITER: int = 1000
