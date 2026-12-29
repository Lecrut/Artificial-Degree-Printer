"""Central repository of every research parameter, exploration schedule type constant, factor levels, smoke overrides and display labels for the tabular Q-Learning tic-tac-toe experiment."""


ALPHA: float = 0.1
GAMMA: float = 0.99
EPSILON_START: float = 1.0
EPSILON_MIN: float = 0.01
EPSILON_DECAY_RATE: float = 0.00033
TRAINING_EPISODES: int = 3000
EVALUATION_EPISODES: int = 500
N_REPETITIONS: int = 5
RANDOM_SEEDS: list[int] = [42, 123, 456, 789, 1024]
EPSILON_SCHEDULE_TYPES: list[str] = ['fixed', 'linear', 'exponential']
EPSILON_SCHEDULE_LEVELS: list[dict[str, str | float]] = [{'epsilon_schedule': 'fixed', 'epsilon_start': 1.0, 'epsilon_min': 1.0, 'epsilon_decay': 0.0}, {'epsilon_schedule': 'linear', 'epsilon_start': 1.0, 'epsilon_min': 0.01, 'epsilon_decay': 0.00033}, {'epsilon_schedule': 'exponential', 'epsilon_start': 1.0, 'epsilon_min': 0.01, 'epsilon_decay': 0.995}]
EPSILON_VALUE_LEVELS: list[float] = [0.01, 0.5, 0.9]
SMOKE_TRAINING_EPISODES: int = 200
SMOKE_EVALUATION_EPISODES: int = 50
SMOKE_N_REPETITIONS: int = 2
SMOKE_RANDOM_SEEDS: list[int] = [42, 123]
SMOKE_OVERRIDES: dict[str, int] = {'TRAINING_EPISODES': 200, 'EVALUATION_EPISODES': 50, 'N_REPETITIONS': 2}
LABELS: dict[str, str] = {'win_rate': 'Odsetek wygranych', 'draw_rate': 'Odsetek remisów', 'loss_rate': 'Odsetek przegranych', 'training_win_rate': 'Odsetek wygranych w trakcie treningu', 'q_learning_decaying_epsilon': 'Q-Learning z dynamicznie malejącym epsilon', 'q_learning_fixed_epsilon': 'Q-Learning ze stałym epsilon', 'q_learning_linear_epsilon': 'Q-Learning z liniowo malejącym epsilon', 'q_learning_exponential_epsilon': 'Q-Learning z wykładniczo malejącym epsilon'}
