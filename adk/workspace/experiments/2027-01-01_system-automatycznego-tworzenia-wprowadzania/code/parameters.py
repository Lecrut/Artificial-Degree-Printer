"""Holds every research parameter of the thesis: variant factor levels, metric display labels, metric identifiers, result file paths, and smoke-test overrides for reduced workloads."""


VARIANTS_LEVELS: list[str] = ['full_harness', 'without_hypergraph']
EXTRACTABLE_METRICS: list[str] = ['tokens_per_task', 'replan_cycles', 'test_pass_rate', 'completion_rate']
MAX_TASKS: int = 10
SMOKE_OVERRIDES: dict[str, int] = {'MAX_TASKS': 5}
LABELS: dict[str, str] = {'tokens_per_task': 'Tokeny na zadanie', 'replan_cycles': 'Cykle przeplanowania', 'test_pass_rate': 'Współczynnik przejścia testów', 'completion_rate': 'Współczynnik ukończenia', 'full_harness': 'Pełny harness ADK', 'without_hypergraph': 'Bez hypergrafu'}
ABLATION_RESULTS_PATH: str = 'adk/workspace/ablation/benchmark_summary.json'
BENCHMARK_RESULTS_PATH: str = 'adk/workspace/benchmarks/benchmark_summary.json'
