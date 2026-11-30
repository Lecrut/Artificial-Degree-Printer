"""Defines the hyperparameters and configuration settings for the Q-Learning Tic-Tac-Toe experiment."""

LEARNING_RATE: float = 0.1
DISCOUNT_FACTOR: float = 0.99
TRAINING_EPISODES: int = 500
EVALUATION_EPISODES: int = 100
REPETITIONS: int = 5
SEEDS: list[int] = [0, 1, 2, 3, 4]
EXPLORATION_START: float = 1.0
EXPLORATION_MIN: float = 0.01
EXPLORATION_DECAY: float = 0.99
