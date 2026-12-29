"""Holds every research parameter: grid-search levels for learning rate alpha, discount factor gamma, and epsilon-strategy, training and evaluation budgets, repetitions, random seeds, smoke-test overrides for workload constants, and display labels for thesis tables and charts."""

TRAINING_EPISODES: int = 5000
EVALUATION_GAMES: int = 200
N_REPETITIONS: int = 3
SEEDS: list[int] = [42, 43, 44]
ALPHA_LEVELS: list[float] = [0.1, 0.3, 0.5, 0.7, 0.9]
GAMMA_LEVELS: list[float] = [0.1, 0.3, 0.5, 0.7, 0.9]
EPSILON_LEVELS: list[str] = ["fixed_0.1", "fixed_0.2", "dynamic"]
EPSILON_START: float = 0.5
EPSILON_END: float = 0.0
INITIAL_EPSILON: float = 0.1
DEFAULT_ALPHA: float = 0.9
DEFAULT_GAMMA: float = 0.4
SMOKE_OVERRIDES: dict[str, object] = {
    "TRAINING_EPISODES": 200,
    "EVALUATION_GAMES": 50,
    "N_REPETITIONS": 1,
    "SEEDS": [42],
}
LABELS: dict[str, str] = {
    "win_rate": "Skuteczność (odsetek wygranych)",
    "win_rate_baseline": "Skuteczność – gracz losowy (odsetek wygranych)",
    "draw_rate": "Odsetek remisów",
    "loss_rate": "Odsetek przegranych",
    "episodes_to_convergence": "Liczba epizodów do zbieżności",
    "q_learning_optimal_params": "Q-Learning – optymalne parametry",
    "q_learning_default_params": "Q-Learning – parametry domyślne (α=0.9, γ=0.4)",
    "baseline_random": "Gracz losowy (odniesienie bazowe)",
    "baseline_qplayer": "QPlayer (wang2018monte) – odniesienie bazowe",
}
