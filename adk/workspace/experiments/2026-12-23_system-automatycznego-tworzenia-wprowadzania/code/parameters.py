"""Declares all research parameters for the ADK harness evaluation experiment: benchmark task ID factor levels, complexity factor levels, number of seeds, per-task timeout, benchmark and production results base paths, and smoke-test override values."""

TASK_IDS_LEVELS: list[str] = ['01_rl_tictactoe', '02_ml_anomaly_detection', '03_graph_pathfinding', '04_federated_learning']
COMPLEXITY_LEVELS: list[int] = [1, 3, 6, 10, 15]
NUM_SEEDS: int = 3
HARNESS_TIMEOUT_PER_TASK_S: int = 2
BENCHMARK_BASE_PATH: str = 'adk/workspace/benchmarks'
PRODUCTION_RESULTS_BASE_PATH: str = 'adk/workspace/experiments'
SMOKE_OVERRIDES: dict[str, int] = {'NUM_SEEDS': 1, 'HARNESS_TIMEOUT_PER_TASK_S': 1}
