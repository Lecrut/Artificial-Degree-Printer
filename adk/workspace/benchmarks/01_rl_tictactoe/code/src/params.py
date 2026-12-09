"""Defines research parameters, experiment constants, and the Grid Search grid for the tabular Q-Learning experiment in Tic-Tac-Toe."""

LEARNING_RATES: list[float] = [0.1, 0.5, 0.9]

DISCOUNT_FACTORS: list[float] = [0.9, 0.95, 0.99]

TRAIN_EPISODES: int = 500

EVAL_EPISODES: int = 100

NUM_REPETITIONS: int = 2

SEEDS: list[int] = [1, 2]

WIN_RATE_THRESHOLD: float = 0.5

TRAINING_EPSILON: float = 1.0

WINDOW_SIZE: int = 50
