"""Centralnie przechowuje wszystkie parametry badawcze eksperymentu: poziomy siatki hiperparametrów Q-Learning (alpha, gamma, epsilon), rozmiary budżetów treningowego i testowego, liczbę powtórzeń, ziaren losowości oraz nadpisania dla smoke-testu."""
import itertools
from typing import Any
ALPHA_LEVELS: list[float] = [0.05, 0.1, 0.3, 0.5, 0.7]
GAMMA_LEVELS: list[float] = [0.8, 0.9, 0.95, 0.99, 1.0]
EPSILON_LEVELS: list[float] = [0.01, 0.1, 0.2, 0.3, 0.5]
TRAINING_EPISODES: int = 10000
TEST_EPISODES: int = 500
N_SEEDS: int = 10
N_REPETITIONS: int = 1
N_TEST_EPISODES: int = 500
SMOKE_OVERRIDES: dict[str, int] = {'TRAINING_EPISODES': 200, 'TEST_EPISODES': 50, 'N_SEEDS': 2, 'N_TEST_EPISODES': 50, 'N_REPETITIONS': 1}

def all_hyperparameter_combinations() -> list[tuple[float, float, float]]:
    """Returns the full Cartesian product of ALPHA_LEVELS, GAMMA_LEVELS and EPSILON_LEVELS as a list of (alpha, gamma, epsilon) tuples."""
    return list(itertools.product(ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_LEVELS))
