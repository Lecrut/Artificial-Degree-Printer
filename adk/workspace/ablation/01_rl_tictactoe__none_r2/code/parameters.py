"""Hold every research parameter as a named constant, including learning hyperparameters, experiment budget, factor levels, smoke overrides and display labels."""
EPISODES: int = 10000
EVAL_EPISODES: int = 200
SEEDS: list[int] = [0, 1, 2]
LEARNING_RATE: float = 0.1
DISCOUNT_FACTOR: float = 0.95
INITIAL_EPSILON: float = 1.0
FINAL_EPSILON: float = 0.01
EPSILON_DECAY_EPISODES: int = 8000
WIN_REWARD: float = 1.0
LOSS_REWARD: float = -1.0
DRAW_REWARD: float = 0.0
EVALUATION_INTERVAL: int = 100
BASELINE_SEED_OFFSET: int = 1000
EPISODES_LEVELS: list[int] = [1000, 5000, 10000]
LEARNING_RATE_LEVELS: list[float] = [0.001, 0.1, 0.5]
SMOKE_OVERRIDES: dict[str, int] = {'EPISODES': 50, 'EVAL_EPISODES': 10, 'EPSILON_DECAY_EPISODES': 50, 'EVALUATION_INTERVAL': 25}
LABELS: dict[str, str] = {'win_rate': 'Odsetek wygranych', 'draw_rate': 'Odsetek remisów', 'loss_rate': 'Odsetek przegranych', 'convergence_episode': 'Epizoda zbieżności', 'q_learning': 'Agent Q-Learning', 'random_agent': 'Losowy gracz'}
