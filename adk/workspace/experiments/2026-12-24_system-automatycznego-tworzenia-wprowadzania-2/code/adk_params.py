"""Hold all research parameters — benchmark task identifiers, composite complexity threshold, correlation bounds, weighting constants for the complexity formula, figure settings, and smoke overrides — as named module-level constants shared across analysis modules."""


BENCHMARK_TASKS: list[str] = ['01_rl_tictactoe', '02_ml_anomaly_detection', '03_graph_pathfinding', '04_federated_learning']
COMPLEXITY_THRESHOLD: float = 5.0
CORRELATION_ALPHA: float = 0.05
STRUCTURAL_WEIGHT: float = 0.6
PROCESS_WEIGHT: float = 0.4
MIN_EVENTS_PER_TASK: int = 1
FIGURE_DPI: int = 150
FIGURE_FORMAT: str = 'png'
SMOKE_OVERRIDES: dict[str, int] = {'MIN_EVENTS_PER_TASK': 1}
