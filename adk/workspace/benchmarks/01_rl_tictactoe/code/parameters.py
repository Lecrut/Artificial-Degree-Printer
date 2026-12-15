"""Holds every research parameter as a named constant: exploration strategies, Q-Learning hyperparameters, training and evaluation configuration, success threshold, and output file path."""

ALPHA: float = 0.1
GAMMA: float = 0.95
EPSILON_FIXED_VALUES: list[float] = [0.1]
EPSILON_DECAY_START: float = 1.0
EPSILON_DECAY_END: float = 0.01
EPSILON_OPTIMISTIC_INIT: float = 0.05
N_SEEDS: int = 5
TRAINING_EPISODES: int = 2000
EVALUATION_EPISODES: int = 100
EVALUATION_INTERVAL: int = 200
WIN_RATE_THRESHOLD: float = 0.7
EXPLORATION_STRATEGIES: list[str] = ['fixed_epsilon', 'decaying_epsilon', 'optimistic_init']
N_RANDOM_EPISODES: int = 50
RESULTS_CSV: str = 'results.csv'
