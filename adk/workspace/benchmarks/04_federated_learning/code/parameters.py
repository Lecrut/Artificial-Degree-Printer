"""Central repository of all research parameters (hyperparameters, data-generation settings, experiment dimensions) used across the federated learning experiment."""
NUM_CLIENTS: int = 10
NUM_ROUNDS: int = 20
NUM_REPETITIONS: int = 5
RANDOM_SEEDS: list[int] = [42, 43, 44, 45, 46]
DIRICHLET_ALPHAS: list[float] = [0.1, 0.5, 1.0]
STRAGGLER_COUNT: int = 2
LEARNING_RATE: float = 0.01
LOCAL_EPOCHS: int = 5
FEDPROX_MU_FIXED: float = 0.01
FEDPROX_MU_ADAPTIVE_SCALE: float = 1.0
N_FEATURES: int = 10
N_CLASSES: int = 5
SAMPLES_PER_CLIENT_MEAN: int = 200
SAMPLES_PER_CLIENT_STD: int = 50
