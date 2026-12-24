"""Entrypoint module that sweeps factor levels, runs both baseline and proposed harnesses, aggregates metrics into results.csv with per-setting and aggregate rows."""
import itertools
import os
import statistics
import pandas as pd
import parameters
from baseline_runner import run_baseline
from proposed_runner import run_proposed
from task_generator import generate_tasks, inject_failures
METRICS: list[str] = ['success_rate', 'quality_score', 'recovery_rate']
METHOD_BASELINE: str = 'baseline'
METHOD_PROPOSED: str = 'proposed'
_FAILURE_RATE_MAP: dict[str, float] = {'low': parameters.FAILURE_RATE_LOW, 'medium': parameters.FAILURE_RATE_MEDIUM, 'high': parameters.FAILURE_RATE_HIGH}
_SMOKE_FACTOR_LEVELS: dict[str, int] = {}

def _filter_smoke_levels(levels: list[str], factor: str) -> list[str]:
    """Removed – smoke overrides only reduce numeric workload, never factor coverage."""
    return list(levels)

def run_experiment() -> None:
    """Orchestrate the full comparative experiment across all factor level combinations.

    Always iterates over the complete cartesian product of
    parameters.TASK_SIZES_LEVELS and parameters.COMPLEXITY_LEVELS so that every
    planned level appears in results.csv with a ``setting`` column of the form
    ``task_size=<level>;complexity=<level>``.  Smoke mode (ADK_SMOKE_RUN) only
    reduces NUM_TASKS, NUM_REPETITIONS and SEEDS via SMOKE_OVERRIDES; it never
    shrinks the set of factor levels.
    """
    num_tasks: int = parameters.NUM_TASKS
    seeds: list[int] = list(parameters.SEEDS)
    num_repetitions: int = parameters.NUM_REPETITIONS
    if os.environ.get('ADK_SMOKE_RUN'):
        num_tasks = parameters.SMOKE_OVERRIDES.get('NUM_TASKS', num_tasks)
        seeds = parameters.SMOKE_OVERRIDES.get('SEEDS', seeds)
        num_repetitions = parameters.SMOKE_OVERRIDES.get('NUM_REPETITIONS', num_repetitions)
    task_size_levels: list[str] = list(parameters.TASK_SIZES_LEVELS)
    complexity_levels: list[str] = list(parameters.COMPLEXITY_LEVELS)
    records: list[dict[str, object]] = []
    for task_size, complexity in itertools.product(task_size_levels, complexity_levels):
        setting = f'{parameters.TASK_SIZE_FACTOR}={task_size};{parameters.COMPLEXITY_FACTOR}={complexity}'
        failure_rate = _FAILURE_RATE_MAP[complexity]
        for seed in seeds:
            for _rep in range(num_repetitions):
                tasks = generate_tasks(num_tasks, task_size, seed)
                tasks = inject_failures(tasks, failure_rate, seed)
                baseline_result = run_baseline(tasks, seed)
                proposed_result = run_proposed(tasks, seed)
                for method, result in [(METHOD_BASELINE, baseline_result), (METHOD_PROPOSED, proposed_result)]:
                    for metric in METRICS:
                        records.append({'method': method, 'metric': metric, 'value': float(result[metric]), 'setting': setting})
    if not records:
        pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']).to_csv('results.csv', index=False)
        return
    df_runs = pd.DataFrame(records)
    agg_rows: list[dict[str, object]] = []
    for (method, metric, setting), group in df_runs.groupby(['method', 'metric', 'setting'], sort=False):
        vals = group['value'].astype(float).tolist()
        agg_rows.append({'method': method, 'metric': metric, 'value': float(statistics.mean(vals)), 'std_dev': float(statistics.stdev(vals)) if len(vals) > 1 else 0.0, 'n_runs': len(vals), 'setting': setting})
    for (method, metric), group in df_runs.groupby(['method', 'metric'], sort=False):
        vals = group['value'].astype(float).tolist()
        agg_rows.append({'method': method, 'metric': metric, 'value': float(statistics.mean(vals)), 'std_dev': float(statistics.stdev(vals)) if len(vals) > 1 else 0.0, 'n_runs': len(vals), 'setting': ''})
    columns = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    df_results = pd.DataFrame(agg_rows)[columns]
    df_results.to_csv('results.csv', index=False)
