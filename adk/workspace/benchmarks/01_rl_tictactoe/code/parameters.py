"""Definiuje stałe parametry badawcze dla eksperymentu Q-Learningu w grze kółko i krzyżyk."""

N_CELLS: int = 9
ALPHA: float = 0.1
GAMMA: float = 0.9
EPSILON_START: float = 1.0
EPSILON_END: float = 0.1
EPISODES_PER_TRAINING: int = 5000
N_REPEATS: int = 5
SEEDS: list[int] = [42, 13, 7, 100, 999]
EVAL_EPISODES: int = 1000
