"""Przechowuje wszystkie parametry badawcze, takie jak liczba powtórzeń, ziarna losowe, budżet treningu oraz hiperparametry Q-Learningu."""

NUM_REPS: int = 10
SEEDS: list[int] = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
TRAIN_EPISODES: int = 500
TEST_EPISODES: int = 200
LEARNING_RATE: float = 0.1
EXPLORATION_RATE: float = 1.0
DISCOUNT_FACTOR: float = 0.95
EXPLORATION_DECAY_RATE: float = 0.999
MIN_EXPLORATION_RATE: float = 0.1
REWARD_WIN: float = 1.0
REWARD_LOSS: float = -1.0
REWARD_DRAW: float = 0.5
