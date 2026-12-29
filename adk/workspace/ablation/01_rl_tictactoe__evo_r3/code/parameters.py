"""Centralised research parameters: learning hyper-constants, training/evaluation episode counts, factor levels for the exploration-parameter sweep, smoke-test overrides, and thesis chart labels."""

LEARNING_RATE: float = 0.1
DISCOUNT_FACTOR: float = 0.95
TRAINING_EPISODES: int = 10000
EVALUATION_EPISODES: int = 200
NUM_REPETITIONS: int = 5
SEEDS: list[int] = [42, 43, 44, 45, 46]
EVAL_INTERVAL: int = 500
EPSILON_INITIAL_LEVELS: list[float] = [0.01, 0.1, 0.3, 0.5, 0.9]
DECAY_SCHEDULE_LEVELS: list[str] = ['none', 'linear', 'exponential', 'step']
DECAY_TOTAL_EPISODES: int = 5000
DECAY_EXP_RATE: float = 3.0
DECAY_EXP_FLOOR: float = 0.001
STEP_DIVISOR: int = 2
STEP_FRACTION: float = 0.1
SMOKE_OVERRIDES: dict[str, int] = {'TRAINING_EPISODES': 200, 'EVALUATION_EPISODES': 20, 'NUM_REPETITIONS': 1, 'EVAL_INTERVAL': 50, 'DECAY_TOTAL_EPISODES': 100}
LABELS: dict[str, str] = {'win_rate': 'Percentage of games won against a random opponent', 'episodes_to_80pct': 'Training episodes needed to reach 80% win rate', 'mean_reward': 'Average reward per training episode', 'avg_episode_length': 'Average number of moves per episode', 'decaying_epsilon': 'Descending epsilon schedule', 'fixed_epsilon': 'Constant epsilon (no decay)', 'none': 'No decay', 'linear': 'Linear decay', 'exponential': 'Exponential decay', 'step': 'Step decay', 'epsilon_initial': 'Initial exploration rate', 'decay_schedule': 'Epsilon decay schedule', 'epsilon_schedule': 'Exploration schedule', 'method': 'Method', 'setting': 'Configuration', 'episodes_to_80pct_noreached': 'Did not reach 80% within training budget'}
