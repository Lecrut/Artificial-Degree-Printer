"""Centralny moduł wszystkich parametrów badawczych: poziomy czynników eksperymentalnych, nadpisania dla runu smoke, etykiety wykresów i statystyczne parametry wspólnego eksperymentu."""
ALPHA_LEVELS: list[float] = [0.01, 0.1, 0.5]
GAMMA_LEVELS: list[float] = [0.9, 0.95, 0.99]
EPSILON_STRATEGIES: list[str] = ['constant', 'decay']
N_REPETITIONS: int = 3
SEEDS: list[int] = [42, 123, 7]
TRAINING_EPISODES: int = 5000
TEST_GAMES: int = 500
ROLLING_WINDOW: int = 100
LEARNING_THRESHOLD: float = 0.8
SMOKE_OVERRIDES: dict[str, int] = {'N_REPETITIONS': 1, 'SEEDS': [42], 'TRAINING_EPISODES': 200, 'TEST_GAMES': 50}
LABELS: dict[str, str] = {'win_rate': 'Skuteczność (win rate)', 'learning_speed': 'Szybkość uczenia (epizody do progu)', 'mean_reward_per_episode': 'Średnia nagroda na epizod', 'q_learning': 'Agent Q-Learning', 'random_agent': 'Losowy gracz', 'alpha': 'Współczynnik uczenia α', 'gamma': 'Współczynnik dyskontowania γ', 'epsilon_strategy': 'Strategia eksploracji ε'}
DECAY_FACTOR: float = 0.995
