"""Holds all research parameters: factor levels for the experimental sweep, iteration and seed counts, verification and quality thresholds, figure styling constants, and smoke-test overrides used across the evaluation pipeline."""

COMPLEXITY_LEVELS: list[float] = [0.0, 0.3, 0.6, 0.9, 1.0]
TASK_SIZE_LEVELS: list[int] = [5, 15, 30, 50, 75]
TASK_COUNT: int = 30
N_SEEDS: int = 5
MAX_RETRIES_PER_TASK: int = 3
VERIFICATION_THRESHOLD: float = 0.85
FAILURE_INJECTION_RATE: float = 0.2
TASK_GENERATION_SEED: int = 42
SMOKE_OVERRIDES: dict = {'TASK_COUNT': 4, 'N_SEEDS': 2, 'MAX_RETRIES_PER_TASK': 1, 'FAILURE_INJECTION_RATE': 0.0}
FIGURE_DPI: int = 150
FIGURE_FIGSIZE: tuple[float, float] = (6.4, 4.8)
COMPARISON_BAR_WIDTH: float = 0.35
