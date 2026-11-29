"""Central configuration for all experiment parameters, hyperparameters, and constants."""

RANDOM_SEEDS: list[int] = [42, 1337, 2024]
N_RUNS: int = 3
N_EPISODES: int = 50000
GAMMA: float = 0.95
ALPHA: float = 0.1
EPSILON_START: float = 1.0
EPSILON_END: float = 0.05
EPSILON_DECAY: float = 0.9995
BOARD_SIZE: int = 3
