"""Entrypoint that defines experimental conditions varying task complexity, feedback rounds, and max retries for both graph_pipeline and linear_pipeline methods, runs the automation pipeline under each condition, collects performance metrics, and writes results.csv."""
import pandas as pd
import numpy as np
import time
import logging
from itertools import product
from typing import Any
from parameters import NUM_EXPERIMENT_RUNS, RANDOM_SEED, TASK_COMPLEXITY_LEVELS, FEEDBACK_LEVELS, MAX_RETRIES_LEVELS, METHOD_GRAPH_PIPELINE, METHOD_LINEAR_PIPELINE, METRICS, RESULTS_FILENAME, PASS_RATE_THRESHOLD, TASK_GRAPH_NODE_TYPES, STAGES
from pipeline import Pipeline
_logger = logging.getLogger(__name__)
_STORAGE_DIR: str = '_exp_state'
_LOG_DIR: str = '_exp_logs'
_DEFAULT_CROSS_EDGE_COMPLEXITY_THRESHOLD: int = 2
_DEFAULT_CROSS_EDGE_MIN_NODE_INDEX: int = 2
_DEFAULT_CROSS_EDGE_MODULO: int = 3
_DEFAULT_TASK_NODE_MULTIPLIER: int = 2
_DEFAULT_TASK_MIN_NODES: int = 2
_REQUIREMENT_COMPLEXITY_MAP: list[tuple[int, str]] = [(2, 'style=technical'), (3, 'include_unit_tests')]

def run() -> None:
    """Entrypoint that orchestrates the full experiment across complexity, feedback, and retry conditions for all pipeline methods."""
    np.random.seed(RANDOM_SEED)
    methods: list[str] = [METHOD_GRAPH_PIPELINE, METHOD_LINEAR_PIPELINE, 'task_graph_pipeline']
    raw_results: list[dict[str, Any]] = []
    for complexity, fb_rounds, max_retries in product(TASK_COMPLEXITY_LEVELS, FEEDBACK_LEVELS, MAX_RETRIES_LEVELS):
        setting_str = f'task_complexity={complexity};feedback={fb_rounds};max_retries={max_retries}'
        tasks = _generate_tasks(complexity, max_retries, METHOD_GRAPH_PIPELINE)
        linear_tasks = _generate_tasks(complexity, max_retries, METHOD_LINEAR_PIPELINE)
        requirements = _generate_requirements(complexity)
        for method in methods:
            for run_idx in range(NUM_EXPERIMENT_RUNS):
                pipeline_id = f'{method}_c{complexity}_f{fb_rounds}_r{max_retries}_run{run_idx}'
                enable_fb = method != METHOD_LINEAR_PIPELINE
                pipeline = Pipeline(pipeline_id, storage_dir=_STORAGE_DIR, log_dir=_LOG_DIR, enable_feedback=enable_fb)
                active_tasks = tasks if method != METHOD_LINEAR_PIPELINE else linear_tasks
                start = time.time()
                vpr = 0.0
                err: float = float('nan')
                result: Any = None
                try:
                    result = pipeline.execute(active_tasks, requirements)
                    vpr = _compute_vpr(pipeline)
                    err = _compute_err(pipeline)
                    for fb_i in range(fb_rounds):
                        fb: dict[str, Any] = {'feedback_id': f'{pipeline_id}_fb{fb_i}', 'comments': f'Round {fb_i + 1} feedback for {method}'}
                        pipeline.process_feedback(fb, result)
                    if pipeline.enable_feedback and fb_rounds > 0:
                        vpr = _compute_vpr(pipeline)
                        err = _compute_err(pipeline)
                except Exception as exc:
                    _logger.warning('Run %s failed: %s', pipeline_id, exc)
                    vpr = 0.0
                    err = float('nan')
                elapsed = time.time() - start
                raw_results.append({'method': method, 'metric': 'verification_pass_rate', 'value': vpr, 'setting': setting_str})
                raw_results.append({'method': method, 'metric': 'execution_time', 'value': elapsed, 'setting': setting_str})
                raw_results.append({'method': method, 'metric': 'error_recovery_rate', 'value': err, 'setting': setting_str})
    _write_results(raw_results)

def _generate_tasks(complexity: int, max_retries: int, method: str) -> list[dict[str, Any]]:
    """Generates a deterministic list of pipeline tasks scaled by complexity level.

    For METHOD_LINEAR_PIPELINE the dependency structure is strictly linear;
    for the graph-pipeline method additional cross-edges are added at higher
    complexity levels.
    """
    tasks: list[dict[str, Any]] = []
    n_nodes = max(complexity * _DEFAULT_TASK_NODE_MULTIPLIER, _DEFAULT_TASK_MIN_NODES)
    is_linear = method == METHOD_LINEAR_PIPELINE
    for i in range(n_nodes):
        stage_idx = i % max(len(STAGES), 1)
        node_type_idx = i % max(len(TASK_GRAPH_NODE_TYPES), 1)
        depends: list[str] = []
        if i > 0:
            depends.append(f'task_{i - 1}')
            if not is_linear and complexity >= _DEFAULT_CROSS_EDGE_COMPLEXITY_THRESHOLD and (i >= _DEFAULT_CROSS_EDGE_MIN_NODE_INDEX) and (i % _DEFAULT_CROSS_EDGE_MODULO == 0):
                depends.append(f'task_{i - 2}')
        tasks.append({'node_id': f'task_{i}', 'stage_type': STAGES[stage_idx], 'node_type': TASK_GRAPH_NODE_TYPES[node_type_idx], 'depends_on': depends, 'max_retries': max_retries})
    return tasks

def _generate_requirements(complexity: int) -> list[str]:
    """Generates a list of pipeline requirements scaled by complexity level."""
    reqs: list[str] = ['generate_source_code', 'generate_documentation', 'create_illustrations']
    for threshold, requirement in _REQUIREMENT_COMPLEXITY_MAP:
        if complexity >= threshold:
            reqs.append(requirement)
    return reqs

def _compute_vpr(pipeline: Pipeline) -> float:
    """Computes verification pass rate from pipeline stage results or status."""
    if pipeline.stage_results:
        n_stages = len(pipeline.stage_results)
        n_passed = sum((1 for r in pipeline.stage_results.values() if isinstance(r, dict) and r.get('status') == 'done'))
        return n_passed / max(n_stages, 1)
    return 1.0 if pipeline.status == 'completed' else 0.0

def _compute_err(pipeline: Pipeline) -> float:
    """Computes error recovery rate from pipeline error counters."""
    ec = pipeline.errors_encountered
    if ec <= 0:
        return 1.0
    return min(pipeline.errors_recovered / ec, 1.0)

def _write_results(raw_results: list[dict[str, Any]]) -> None:
    """Aggregates raw experiment results and writes the tidy results CSV."""
    df = pd.DataFrame(raw_results)
    per_setting = df.groupby(['method', 'metric', 'setting'])['value'].agg(value='mean', std_dev='std', n_runs='count').reset_index()
    agg_rows: list[dict[str, Any]] = []
    for (meth, met), grp in df.groupby(['method', 'metric']):
        agg_rows.append({'method': meth, 'metric': met, 'setting': '', 'value': grp['value'].mean(), 'std_dev': grp['value'].std(), 'n_runs': len(grp)})
    agg_df = pd.DataFrame(agg_rows)
    results_df = pd.concat([per_setting, agg_df], ignore_index=True)
    results_df = results_df[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    results_df['n_runs'] = results_df['n_runs'].astype(int)
    results_df.to_csv(RESULTS_FILENAME, index=False)

def _parse_setting_value(setting_str: str, key: str) -> Any:
    """Extracts the integer value for a given key from a semicolon-delimited setting string."""
    for pair in setting_str.split(';'):
        k, v = pair.split('=', 1)
        if k.strip() == key:
            return int(v.strip())
    return None
