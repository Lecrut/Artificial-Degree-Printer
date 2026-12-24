"""Declares research parameters: benchmark task ID levels, complexity factor levels, number of seeds, harness timeout per task, benchmark results base path, and smoke-test overrides for the ADK harness evaluation experiment."""

TASK_IDS_LEVELS: list[str] = ['01_rl_tictactoe', '02_ml_anomaly_detection', '03_graph_pathfinding', '04_federated_learning']
COMPLEXITY_LEVELS: list[int] = [0, 2, 4, 6, 8, 10]
NUM_SEEDS: int = 3
HARNESS_TIMEOUT_PER_TASK_S: int = 2
BENCHMARK_BASE_PATH: str = 'adk/workspace/benchmarks'
SMOKE_OVERRIDES: dict = {'NUM_SEEDS': 1, 'HARNESS_TIMEOUT_PER_TASK_S': 1}
