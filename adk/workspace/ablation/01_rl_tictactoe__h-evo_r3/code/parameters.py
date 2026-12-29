"""Holds all research parameters as named constants: factor levels for the hyperparameter sweep (alpha, gamma, episodes), exploration rate, evaluation sizes, seed count, smoke overrides, metric names and display labels for methods, metrics and factor levels."""

ALPHA_LEVELS: list[float] = [0.001, 0.01, 0.1, 0.5]
GAMMA_LEVELS: list[float] = [0.9, 0.95, 0.99, 0.999]
EPISODES_LEVELS: list[int] = [1000, 5000, 10000]
EPSILON: float = 0.1
N_SEEDS: int = 5
N_EVAL_EPISODES: int = 10000
N_EVAL_VS_RANDOM: int = 1000
SMOKE_OVERRIDES: dict[str, int] = {'N_SEEDS': 1, 'N_EVAL_EPISODES': 200, 'N_EVAL_VS_RANDOM': 200}
LABELS: dict[str, str] = {'q_learning': 'Agent Q-Learning', 'random_agent': 'Gracz losowy', 'win_rate': 'Wskaźnik wygranych i remisów', 'mean_episode_reward': 'Średnia nagroda na epizod', 'convergence_episodes': 'Liczba epizodów do zbieżności', 'alpha': 'Współczynnik uczenia α', 'gamma': 'Współczynnik dyskontowania γ', 'episodes': 'Liczba epizodów treningowych'}
METRIC_NAMES: list[str] = ['win_rate', 'mean_episode_reward', 'convergence_episodes']
