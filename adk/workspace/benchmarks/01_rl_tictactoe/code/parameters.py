"""Holds every research parameter as a named module-level constant: hyperparameter sweep grids, epsilon-greedy exploration schedule, training and evaluation budget sizes, random seeds, convergence thresholds, default hyperparameter values, reward values, and game/board constants."""

# --- Hyperparameter sweep grids ---
ALPHA_VALUES: list[float] = [0.01, 0.05, 0.1, 0.3, 0.5]
GAMMA_VALUES: list[float] = [0.9, 0.95, 0.99]

# --- Epsilon-greedy exploration schedule ---
EPSILON_START: float = 1.0
EPSILON_END: float = 0.01
EPSILON_DECAY: float = 0.995

# --- Training and evaluation budget sizes ---
TRAINING_EPISODES: int = 2000
EVALUATION_EPISODES: int = 200

# --- Random seeds ---
NUM_SEEDS: int = 3
RANDOM_SEEDS: list[int] = [42, 123, 456]

# --- Convergence criteria ---
CONVERGENCE_THRESHOLD: float = 0.9
CONVERGENCE_EPISODE_LIMIT: int = 10000

# --- Default hyperparameter values ---
ALPHA: float = 0.1
GAMMA: float = 0.95
EPSILON: float = 1.0

# --- Reward values ---
REWARD_WIN: float = 1.0
REWARD_LOSE: float = -1.0
REWARD_DRAW: float = 0.5

# --- Game / board constants ---
NUM_CELLS: int = 9
BOARD_SIZE: int = 3
