"""Defines the research parameters and hyperparameters for the federated learning experiment."""
NUM_CLIENTS: int = 10
NUM_SAMPLES: int = 1000
DIM_FEATURES: int = 20
NUM_CLASSES: int = 3
DIRICHLET_ALPHA: float = 0.1
STRAGGLER_RATE: float = 0.2
NUM_ROUNDS: int = 20
SEEDS: list[int] = [42, 13, 7, 101, 17]
LOCAL_EPOCHS: int = 2
LEARNING_RATE: float = 0.01
MU_FEDPROX: float = 0.5
TEST_SIZE: float = 0.2
