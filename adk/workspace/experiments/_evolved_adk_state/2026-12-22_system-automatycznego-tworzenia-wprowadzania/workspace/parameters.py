"""Centralises all research parameters, experimental factor levels, configuration defaults, and smoke-run overrides for the pipeline evaluation experiment."""

N_REPETITIONS: int = 5
N_SEEDS: int = 3
RANDOM_SEED: int = 42

TASK_COMPLETION_LEVELS: list[float] = [0.5, 0.7, 0.8, 0.9, 1.0]
COMPLEXITY_LEVELS: list[int] = [1, 3, 5, 8]

PIPELINE_CONFIG: dict[str, int] = {
    "max_retries": 3,
    "timeout_s": 30,
    "max_parallel_nodes": 4,
}

SMOKE_OVERRIDES: dict[str, int] = {
    "N_REPETITIONS": 2,
    "N_SEEDS": 1,
}
