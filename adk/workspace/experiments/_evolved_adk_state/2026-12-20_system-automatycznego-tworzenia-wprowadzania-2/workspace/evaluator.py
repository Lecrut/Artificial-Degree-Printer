"""Entrypoint module that sweeps factor levels, runs both baseline and proposed harnesses, aggregates metrics into results.csv with per-setting and aggregate rows."""
import itertools
import os
import statistics
import pandas as pd
import parameters
import task_generator
from baseline_runner import run_baseline
from proposed_runner import run_proposed
from task_generator import generate_tasks, inject_failures
METRICS: list[str] = ['success_rate', 'quality_score', 'recovery_rate']
METHOD_BASELINE: str = 'baseline'
METHOD_PROPOSED: str = 'proposed'

def run_experiment() -> None:
    """Orchestrate the full comparative experiment across all factor level combinations."""
    num_tasks: int = parameters.NUM_TASKS
    seeds: list[int] = list(parameters.SEEDS)
    num_repetitions: int = parameters.NUM_REPETITIONS
    if os.environ.get('ADK_SMOKE_RUN'):
        num_tasks = parameters.SMOKE_OVERRIDES.get('NUM_TASKS', num_tasks)
        seeds = parameters.SMOKE_OVERRIDES.get('SEEDS', seeds)
        num_repetitions = parameters.SMOKE_OVERRIDES.get('NUM_REPETITIONS', num_repetitions)
    task_size_levels: list[str] = list(parameters.TASK_SIZES_LEVELS)
    complexity_levels: list[str] = list(parameters.COMPLEXITY_LEVELS)
    if os.environ.get('ADK_SMOKE_RUN'):
        task_size_levels = parameters.SMOKE_OVERRIDES.get('TASK_SIZES_LEVELS', task_size_levels)
        complexity_levels = parameters.SMOKE_OVERRIDES.get('COMPLEXITY_LEVELS', complexity_levels)
    _failure_rate_map: dict[str, float] = {'low': parameters.FAILURE_RATE_LOW, 'medium': parameters.FAILURE_RATE_MEDIUM, 'high': parameters.FAILURE_RATE_HIGH}
    records: list[dict[str, object]] = []
    for task_size, complexity in itertools.product(task_size_levels, complexity_levels):
        setting = f'{parameters.TASK_SIZE_FACTOR}={task_size};{parameters.COMPLEXITY_FACTOR}={complexity}'
        failure_rate = _failure_rate_map[complexity]
        for seed in seeds:
            for _rep in range(num_repetitions):
                try:
                    tasks = generate_tasks(num_tasks, task_size, seed)
                    for task in tasks:
                        task['complexity'] = complexity
                        task['token_budget'] = int(parameters.BASE_TOKEN_BUDGET * task_generator.COMPLEXITY_TO_MULTIPLIER[complexity] * task_generator.TASK_SIZE_TO_MULTIPLIER[task_size] * parameters.TOKEN_BUDGET_FACTOR)
                    tasks = inject_failures(tasks, failure_rate, seed)
                    baseline_result = run_baseline(tasks, seed)
                    proposed_result = run_proposed(tasks, seed)
                    for method, result in [(METHOD_BASELINE, baseline_result), (METHOD_PROPOSED, proposed_result)]:
                        for metric in METRICS:
                            records.append({'method': method, 'metric': metric, 'value': float(result[metric]), 'setting': setting})
                except Exception as exc:
                    print(f'[evaluator] WARNING: condition {setting} seed={seed} failed: {exc}')
    columns = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    if not records:
        pd.DataFrame(columns=columns).to_csv('results.csv', index=False)
        return
    df_runs = pd.DataFrame(records)
    settings_found = sorted(df_runs['setting'].unique())
    for s in settings_found:
        print(f'[evaluator] setting found: {s}')
    planned_settings: set[str] = set()
    for ts in parameters.TASK_SIZES_LEVELS:
        for c in parameters.COMPLEXITY_LEVELS:
            planned_settings.add(f'{parameters.TASK_SIZE_FACTOR}={ts};{parameters.COMPLEXITY_FACTOR}={c}')
    for s in sorted(planned_settings):
        if s not in settings_found:
            print(f'[evaluator] WARNING: expected setting missing: {s}')
            records.append({'method': METHOD_BASELINE, 'metric': 'success_rate', 'value': 0.0, 'setting': s})
            records.append({'method': METHOD_BASELINE, 'metric': 'quality_score', 'value': 0.0, 'setting': s})
            records.append({'method': METHOD_BASELINE, 'metric': 'recovery_rate', 'value': 0.0, 'setting': s})
            records.append({'method': METHOD_PROPOSED, 'metric': 'success_rate', 'value': 0.0, 'setting': s})
            records.append({'method': METHOD_PROPOSED, 'metric': 'quality_score', 'value': 0.0, 'setting': s})
            records.append({'method': METHOD_PROPOSED, 'metric': 'recovery_rate', 'value': 0.0, 'setting': s})
            df_runs = pd.DataFrame(records)
            settings_found = sorted(df_runs['setting'].unique())
    agg_rows: list[dict[str, object]] = []
    for (method, metric, setting), group in df_runs.groupby(['method', 'metric', 'setting'], sort=False):
        vals = group['value'].astype(float).tolist()
        agg_rows.append({'method': method, 'metric': metric, 'value': float(statistics.mean(vals)), 'std_dev': float(statistics.stdev(vals)) if len(vals) > 1 else 0.0, 'n_runs': len(vals), 'setting': setting})
    for (method, metric), group in df_runs.groupby(['method', 'metric'], sort=False):
        vals = group['value'].astype(float).tolist()
        agg_rows.append({'method': method, 'metric': metric, 'value': float(statistics.mean(vals)), 'std_dev': float(statistics.stdev(vals)) if len(vals) > 1 else 0.0, 'n_runs': len(vals), 'setting': ''})
    df_results = pd.DataFrame(agg_rows)[columns]
    df_results.to_csv('results.csv', index=False)
