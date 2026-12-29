"""Central repository for every research parameter of the Q-Learning tic-tac-toe experiment:
training and testing episode counts, random seeds, learning hyper-parameters, factor levels
for initialization and exploration, smoke-test overrides, and human-readable labels for thesis
tables and charts.
"""
from typing import Any

# ---------------------------------------------------------------------------
# Training / evaluation budget
# ---------------------------------------------------------------------------
TRAINING_EPISODES: int = 2000
TEST_EPISODES: int = 500
SEEDS: list[int] = [42, 123, 456, 789, 1024]

# ---------------------------------------------------------------------------
# Q-Learning hyper-parameters
# ---------------------------------------------------------------------------
LEARNING_RATE: float = 0.1
DISCOUNT_FACTOR: float = 0.99
DEPTH_HEURISTIC_SCALE: float = 0.1

# ---------------------------------------------------------------------------
# Factor levels swept in the experiment
# ---------------------------------------------------------------------------
INIT_LEVELS: list[str] = ["zeros", "optimistic", "depth_based"]
EPSILON_SCHEDULE_LEVELS: list[tuple[str, float | None]] = [
    ("fixed_0.05", 0.05),
    ("fixed_0.1", 0.1),
    ("fixed_0.2", 0.2),
    ("linear_decay", None),
]

# ---------------------------------------------------------------------------
# Smoke-test overrides (small workload for fast CI runs)
# ---------------------------------------------------------------------------
SMOKE_TRAINING_EPISODES: int = 50
SMOKE_TEST_EPISODES: int = 20
SMOKE_SEEDS: list[int] = [42]
SMOKE_OVERRIDES: dict[str, int | list[int]] = {
    "TRAINING_EPISODES": SMOKE_TRAINING_EPISODES,
    "TEST_EPISODES": SMOKE_TEST_EPISODES,
    "SEEDS": SMOKE_SEEDS,
}

# ---------------------------------------------------------------------------
# Human-readable labels (Polish) for thesis tables and charts
# ---------------------------------------------------------------------------
LABELS: dict[str, str] = {
    "win_rate": "Skuteczność (procent wygranych)",
    "loss_rate": "Odsetek przegranych",
    "draw_rate": "Odsetek remisów",
    "ql_best": "Q-Learning (najlepsza konfiguracja)",
    "ql_standard": "Q-Learning (standardowa konfiguracja: zerowa inicjalizacja, epsilon=0.1)",
    "random": "Agent losowy",
    "zeros": "Inicjalizacja zerowa",
    "optimistic": "Inicjalizacja optymistyczna",
    "depth_based": "Inicjalizacja głębokościowa",
    "fixed_0.05": "Stały epsilon = 0.05",
    "fixed_0.1": "Stały epsilon = 0.1",
    "fixed_0.2": "Stały epsilon = 0.2",
    "linear_decay": "Wygaszanie liniowe (epsilon 1.0 \u2192 0.01)",
}
