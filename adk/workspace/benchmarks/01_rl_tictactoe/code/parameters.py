"""Centralized configuration constants for the Q-Learning tic-tac-toe experiment."""

EPSILON_VALUES: list[float] = [0.1, 0.01]

ALPHA_VALUES: list[float] = [0.1, 0.5]

TRAINING_EPISODES: int = 5000

N_SEEDS: int = 3

N_EVAL_GAMES: int = 500

SEEDS: list[int] = [42, 123, 2024]

REWARD_WIN: float = 1.0

REWARD_DRAW: float = 0.5

REWARD_LOSS: float = -1.0

DISCOUNT_FACTOR: float = 0.99

CONVERGENCE_THRESHOLD: float = 0.9

CONVERGENCE_WINDOW: int = 100

HIGH_WIN_THRESHOLD: float = 0.6

LOW_WIN_THRESHOLD: float = 0.3

EVAL_SEED_OFFSET: int = 1000000
