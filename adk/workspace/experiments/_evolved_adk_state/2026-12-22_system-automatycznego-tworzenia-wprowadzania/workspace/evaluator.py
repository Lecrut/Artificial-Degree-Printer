"""Orchestrates the full experiment by running the DAG-based pipeline and the sequential baseline across all parameterised conditions and repetitions, writing results.csv with tidy rows of method, metric, value, std_dev, n_runs, and setting."""
import pandas as pd
from itertools import product
from parameters import N_REPETITIONS
from parameters import N_SEEDS
from parameters import RANDOM_SEED
from parameters import TASK_COMPLETION_LEVELS
from parameters import COMPLEXITY_LEVELS
from parameters import PIPELINE_CONFIG
from parameters import SMOKE_OVERRIDES
from task_graph import TaskGraph
from task_graph import TaskNode
from task_generator import TaskSpec
from task_generator import generate_tasks
from pipeline import Pipeline
from pipeline import PipelineResult
from baseline import BaselinePipeline
from baseline import BaselineResult
TASK_COUNT_BASE: int = 10
RESULTS_FILENAME: str = 'results.csv'

def run_experiment() -> None:
    """Entry point that executes the full experimental protocol and writes results.csv to the workspace root."""
    n_repetitions: int = N_REPETITIONS
    n_seeds: int = N_SEEDS
    if 'N_REPETITIONS' in SMOKE_OVERRIDES:
        n_repetitions = SMOKE_OVERRIDES['N_REPETITIONS']
    if 'N_SEEDS' in SMOKE_OVERRIDES:
        n_seeds = SMOKE_OVERRIDES['N_SEEDS']
    dag_rows: list[dict[str, object]] = []
    seq_rows: list[dict[str, object]] = []
    for complexity, task_completion in product(COMPLEXITY_LEVELS, TASK_COMPLETION_LEVELS):
        setting_str = f'complexity={complexity};task_completion={task_completion}'
        dag_vs: list[float] = []
        dag_err: list[float] = []
        seq_vs: list[float] = []
        seq_err: list[float] = []
        for _ in range(n_repetitions):
            seed = RANDOM_SEED + len(dag_vs)
            task_count = max(1, round(TASK_COUNT_BASE * task_completion))
            tasks = generate_tasks(task_count, complexity, seed)
            graph = TaskGraph()
            for task_spec in tasks:
                node = TaskNode(node_id=task_spec.task_id, task_type=task_spec.category)
                graph.add_node(node)
            for task_spec in tasks:
                for dep_id in task_spec.dependencies:
                    graph.add_edge(dep_id, task_spec.task_id)
            pipeline_result = Pipeline().run(graph, tasks, seed)
            dag_vs.append(pipeline_result.success_rate)
            dag_err.append(pipeline_result.error_recovery_rate)
            baseline_result = BaselinePipeline(seed).run(tasks)
            seq_vs.append(baseline_result.verification_success_rate)
            seq_err.append(baseline_result.error_recovery_rate)
        n_runs = len(dag_vs)
        dag_vsr_mean = sum(dag_vs) / n_runs
        dag_vsr_std = (sum(((x - dag_vsr_mean) ** 2 for x in dag_vs)) / n_runs) ** 0.5
        dag_error_mean = sum(dag_err) / n_runs
        dag_error_std = (sum(((x - dag_error_mean) ** 2 for x in dag_err)) / n_runs) ** 0.5
        seq_vsr_mean = sum(seq_vs) / n_runs
        seq_vsr_std = (sum(((x - seq_vsr_mean) ** 2 for x in seq_vs)) / n_runs) ** 0.5
        seq_error_mean = sum(seq_err) / n_runs
        seq_error_std = (sum(((x - seq_error_mean) ** 2 for x in seq_err)) / n_runs) ** 0.5
        dag_rows.append({'method': 'dag_pipeline', 'metric': 'verification_success_rate', 'value': dag_vsr_mean, 'std_dev': dag_vsr_std, 'n_runs': n_runs, 'setting': setting_str})
        dag_rows.append({'method': 'dag_pipeline', 'metric': 'error_recovery_rate', 'value': dag_error_mean, 'std_dev': dag_error_std, 'n_runs': n_runs, 'setting': setting_str})
        seq_rows.append({'method': 'sequential_pipeline', 'metric': 'verification_success_rate', 'value': seq_vsr_mean, 'std_dev': seq_vsr_std, 'n_runs': n_runs, 'setting': setting_str})
        seq_rows.append({'method': 'sequential_pipeline', 'metric': 'error_recovery_rate', 'value': seq_error_mean, 'std_dev': seq_error_std, 'n_runs': n_runs, 'setting': setting_str})
    all_rows = list(dag_rows) + list(seq_rows)
    for method in ['dag_pipeline', 'sequential_pipeline']:
        for metric in ['verification_success_rate', 'error_recovery_rate']:
            vals = [r['value'] for r in all_rows if r['method'] == method and r['metric'] == metric and (r['setting'] != '')]
            n_cond = len(vals)
            if n_cond == 0:
                continue
            agg_mean = sum(vals) / n_cond
            agg_std = (sum(((x - agg_mean) ** 2 for x in vals)) / n_cond) ** 0.5
            total_runs = sum((int(r['n_runs']) for r in all_rows if r['method'] == method and r['metric'] == metric))
            all_rows.append({'method': method, 'metric': metric, 'value': agg_mean, 'std_dev': agg_std, 'n_runs': total_runs, 'setting': ''})
    df = pd.DataFrame(all_rows)
    df.to_csv(RESULTS_FILENAME, index=False)
