"""Holds every research parameter—hyperparameter factor levels, episode budgets, seed counts, smoke overrides, and metric/method labels—imported by all other modules."""

ALPHA_LEVELS: list[float] = [0.001, 0.01, 0.1, 0.5]
GAMMA_LEVELS: list[float] = [0.9, 0.95, 0.99]
EPSILON_LEVELS: list[float] = [0.01, 0.1, 0.3]

TRAIN_EPISODES: int = 5000
EVAL_EPISODES: int = 2000
NUM_SEEDS: int = 30

TRAIN_EPISODES_SMOKE: int = 200
EVAL_EPISODES_SMOKE: int = 100
NUM_SEEDS_SMOKE: int = 3

SMOKE_OVERRIDES: dict[str, int] = {
    "TRAIN_EPISODES": TRAIN_EPISODES_SMOKE,
    "EVAL_EPISODES": EVAL_EPISODES_SMOKE,
    "NUM_SEEDS": NUM_SEEDS_SMOKE,
}

LABELS: dict[str, str] = {
    "win_rate": "Wskaźnik wygranych",
    "avg_reward": "Średnia nagroda",
    "convergence_episode": "Epizod zbieżności",
    "q_table_size": "Rozmiar tabeli Q",
    "q_learning": "Q-Learning",
    "random": "Losowy gracz (Random)",
}
