"""Entrypoint that discovers benchmark tasks, runs both the linear baseline and ADK simulator across all complexity factor levels and seeds, performs fidelity comparison against production results, aggregates all metrics into tidy rows, and writes results.csv. The experiment varies one factor: complexity_level (keys of setting: complexity_level). For each method and each metric it writes per-complexity-level rows and a single aggregate row per method-metric pair with empty setting. The hypothesis compares method='adk_harness' against baseline='linear_pipeline' on metric='task_success_rate' (better='higher')."""
from typing import Any
import random
import time
from parameters import BENCHMARK_BASE_PATH, COMPLEXITY_LEVELS, NUM_SEEDS, PRODUCTION_RESULTS_BASE_PATH
from benchmark_loader import BenchmarkSpec, discover_benchmarks, load_production_outcomes
from linear_baseline import run_linear_pipeline
from adk_simulator import run_adk_pipeline, compare_with_production
from evaluator import aggregate_all_results, write_results_csv
SEED_BASE: int = 0
OUTPUT_CSV_PATH: str = 'results.csv'

def run_experiment() -> None:
    """Entrypoint that orchestrates the full evaluation experiment and writes results.csv to OUTPUT_CSV_PATH. The experiment varies the factor complexity_level (keys of the setting column: 'complexity_level'). The function produces metrics: task_success_rate for method='adk_harness' and method='linear_pipeline', mean_repair_cycles for method='adk_harness' and method='linear_pipeline', throughput_tasks_per_minute for method='adk_harness' and method='linear_pipeline', and simulator_fidelity for method='adk_harness'. The hypothesis compares method='adk_harness' against baseline='linear_pipeline' on metric='task_success_rate' (better='higher').

    Procedure: (1) Discover benchmarks via discover_benchmarks(BENCHMARK_BASE_PATH). For every level in COMPLEXITY_LEVELS, build a filtered task list by creating lightweight BenchmarkSpec copies whose results_dir encodes the complexity level as '<original_dir>/complexity_<level>' so that downstream functions (run_linear_pipeline, run_adk_pipeline) perceive different complexity values from the task specs and produce per-level results. (2) For every seed index i in range(NUM_SEEDS) (seed = SEED_BASE + i), for each complexity level, call run_linear_pipeline(level_tasks, seed) and run_adk_pipeline(level_tasks, seed), collecting returned dicts into per-level, per-method lists. (3) For fidelity, for each seed i, for each discovered task spec, call load_production_outcomes(task_spec.task_id) and compare_with_production(task_spec, production_outcomes), collecting per-task comparison dicts into a per-seed list. (4) Flatten the per-level, per-method lists into flat lists (one entry per seed) and pass them along with the fidelity results to aggregate_all_results, which groups outcomes by the complexity_level key present in each per-task dict and emits tidy rows: one row per (method, metric, complexity_level) present in the data plus one aggregate row per (method, metric) with empty setting. (5) Write the rows via write_results_csv to OUTPUT_CSV_PATH.

    If no benchmarks are discovered the function writes a results.csv containing only the header line. Two calls with the same workspace state produce identical results.csv content (deterministic via fixed seed values)."""
    raise NotImplementedError
