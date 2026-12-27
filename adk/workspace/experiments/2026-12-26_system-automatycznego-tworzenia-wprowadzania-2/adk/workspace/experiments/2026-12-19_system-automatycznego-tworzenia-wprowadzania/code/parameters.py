"""Defines all research parameters, evaluation factor levels, metrics configuration, ablation variant names, smoke-test overrides, and file-system paths to existing benchmark data used across the analysis and experiment pipeline."""
from pathlib import Path

TASK_IDS: list[str] = ['task_01', 'task_02', 'task_03', 'task_04', 'task_05']
ABLATION_VARIANTS: list[str] = ['full_system', 'no_hypergraph', 'no_self_evolution', 'no_harness_engineering']
METRICS: list[str] = ['test_pass_rate', 'code_quality', 'text_consistency', 'overall_quality']
METRIC_THRESHOLDS: dict[str, float] = {'test_pass_rate': 0.6, 'code_quality': 0.5, 'text_consistency': 0.5, 'overall_quality': 0.55}
SCORE_SCALE: float = 1.0
COMPLEXITY_LEVELS: list[str] = ['low', 'medium', 'high']
SMOKE_OVERRIDES: dict[str, list[str] | int] = {'TASK_IDS': ['task_01'], 'COMPLEXITY_LEVELS': ['low']}
BENCHMARK_RESULTS_DIR: str = 'adk/workspace/benchmarks'
LOGS_DIR: str = 'adk/workspace/benchmarks'
