"""Defines the research hyperparameters, training budget, evaluation settings, and random seeds for the Q-Learning experiment."""

LEARNING_RATE: float = 0.1
DISCOUNT_FACTOR: float = 0.95
EXPLORATION_RATE: float = 1.0
TOTAL_EPISODES: int = 1000
EVALUATION_EPISODES: int = 200
NUM_SEEDS: int = 5
SEEDS: list[int] = [42, 123, 777, 2024, 314]
EPSILON_DECAY: float = 0.999
EPSILON_MIN: float = 0.01
NUM_ACTIONS: int = 9
