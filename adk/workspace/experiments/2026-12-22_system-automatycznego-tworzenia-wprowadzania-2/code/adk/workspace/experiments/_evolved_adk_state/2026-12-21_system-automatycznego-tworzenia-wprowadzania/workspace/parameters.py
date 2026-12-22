"""Centralized experiment configuration parameters for the automation pipeline."""

TASK_GRAPH_NODE_TYPES: list[str] = [
    'planning', 'prompt_building', 'content_generation',
    'verification', 'figure_creation', 'feedback_integration',
]

MAX_RETRIES: int = 3

STAGES: list[str] = [
    'planning', 'prompt_building', 'content_generation',
    'verification', 'figure_creation', 'feedback_integration',
]

CONTEXT_WINDOW: int = 4096

MAX_PIPELINE_DEPTH: int = 5

SMOKE_OVERRIDES: dict[str, int] = {
    'CONTEXT_WINDOW': 512,
    'MAX_RETRIES': 1,
    'NUM_EXPERIMENT_RUNS': 1,
    'MAX_PIPELINE_DEPTH': 2,
}

NUM_EXPERIMENT_RUNS: int = 3

RANDOM_SEED: int = 42

METHOD_GRAPH_PIPELINE: str = 'graph_pipeline'

METHOD_LINEAR_PIPELINE: str = 'linear_pipeline'

METRICS: list[str] = [
    'verification_pass_rate', 'execution_time', 'error_recovery_rate',
]

PASS_RATE_THRESHOLD: float = 0.8

RESULTS_FILENAME: str = 'results.csv'

TASK_COMPLEXITY_LEVELS: list[int] = [1, 2, 3]

FEEDBACK_LEVELS: list[int] = [0, 1, 2, 3]

MAX_RETRIES_LEVELS: list[int] = [1, 2, 3, 4, 5]

TASK_NODE_MULTIPLIER: int = 2

TASK_MIN_NODES: int = 2

CROSS_EDGE_COMPLEXITY_THRESHOLD: int = 2

CROSS_EDGE_MIN_NODE_INDEX: int = 2

CROSS_EDGE_MODULO: int = 3

REQUIREMENT_COMPLEXITY_MAP: list[tuple[int, str]] = [
    (2, 'style=technical'),
    (3, 'include_unit_tests'),
]

FIGURE_DPI: int = 150

FIGURE_FORMAT: str = 'png'
