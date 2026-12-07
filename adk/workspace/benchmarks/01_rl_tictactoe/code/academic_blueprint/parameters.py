"""Defines the static experimental parameters for the Q-Learning Tic-Tac-Toe study, including training budgets and hyperparameters."""
from typing import List
N_EPISODES_PER_RUN: int = 1000
N_RUNS: int = 3
SEEDS: List[int] = [42, 123, 456]
EVAL_EPISODES: int = 500
ALPHA: float = 0.1
GAMMA: float = 0.9
EPSILON_START: float = 1.0
EPSILON_END: float = 0.0
EPSILON_DECAY: float = 0.999
EPSILON_DECAY_INTERVAL: int = 10
