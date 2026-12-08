"""Configuration module defining all research parameters, learning hyperparameters, and experimental settings for the Tic-Tac-Toe Q-Learning study."""

STATE_SPACE_SIZE: int = 3 ** 9
ACTION_SPACE_SIZE: int = 9
DISCOUNT_GAMMA: float = 0.99
LEARNING_RATE: float = 0.1
EXPLORATION_RATE_INITIAL: float = 1.0
EXPLORATION_RATE_DECAY: float = 0.999
EXPLORATION_RATE_MIN: float = 0.01
NUM_TRAINING_EPISODES: int = 50000
NUM_EVALUATION_EPISODES: int = 1000
NUM_SEEDS: int = 3
EXPERIMENT_TIME_LIMIT: int = 180
SEEDS: list[int] = [42, 123, 999]
REWARD_WIN: float = 1.0
REWARD_LOSE: float = -1.0
REWARD_DRAW: float = 0.0
REWARD_STEP: float = -0.01
EPSILON_GREEDY_THRESHOLD: float = 0.05
