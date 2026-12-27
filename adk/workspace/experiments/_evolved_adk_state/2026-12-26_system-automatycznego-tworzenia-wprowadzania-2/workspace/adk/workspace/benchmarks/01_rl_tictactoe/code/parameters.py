"""Holds all research parameters including hyperparameter factor levels for the sensitivity sweep, smoke overrides, training configuration, and constants used throughout the experiment."""

LEARNING_RATES_LEVELS: list[float] = [0.05, 0.1, 0.3, 0.5, 0.8]
EPSILONS_LEVELS: list[float] = [0.05, 0.1, 0.3, 0.5]
GAMMAS_LEVELS: list[float] = [0.9, 0.95, 0.99]
N_EPISODES: int = 10000
N_SEEDS: int = 5
N_EVAL_GAMES: int = 200
SEED_BASE: int = 42
N_EVAL_EPISODES: int = 100
TRAINING_STEPS: int = 2000
SMOKE_OVERRIDES: dict[str, int] = {'N_EPISODES': 500, 'N_SEEDS': 2, 'N_EVAL_GAMES': 50, 'N_EVAL_EPISODES': 20, 'TRAINING_STEPS': 100}
