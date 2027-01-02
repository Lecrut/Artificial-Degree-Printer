"""Experiment entrypoint that loads existing benchmark results, computes aggregate metrics and per-dataset status-group comparisons, and writes tidy results.csv. The experiment varies two conditions: dataset (keys: dataset=benchmarks, dataset=ablation) and status_group (keys: status_group=completed, status_group=gapped, status_group=aggregate). It writes rows with method = 'completed' (tasks whose status starts with COMPLETED but are not in gapped statuses), method = 'gapped' (tasks whose status is exactly COMPLETED_WITH_FAILURES or COMPLETED_WITH_GAPS), and method = 'aggregate' (all tasks combined) for each metric listed in the docstring: median_replan_count, median_total_tokens, median_elapsed_seconds, median_repair_cycles, completion_rate — each measured for every method value. The hypothesis compares method 'completed' against baseline 'gapped' on metric 'median_total_tokens'."""
import csv
import statistics
from typing import Any
from load_benchmarks import load_tasks
from compute_metrics import aggregate_metrics
from compare_variants import compare_status_groups
from compare_variants import find_disproportionate
from parameters import DATASET_LEVELS
from parameters import LABELS
from parameters import COMPLETED_STATUSES
from parameters import GAPPED_STATUSES
from parameters import REPLAN_COUNT_LEVELS
from parameters import REPAIR_CYCLES_LEVELS
RESULTS_CSV_PATH: str = 'results.csv'
TASKS_DETAIL_CSV_PATH: str = 'tasks_detail.csv'
_METRIC_KEYS: list[str] = ['median_replan_count', 'median_total_tokens', 'median_elapsed_seconds', 'median_repair_cycles', 'completion_rate']
_METHOD_COMPLETED: str = 'completed'
_METHOD_GAPPED: str = 'gapped'
_METHOD_AGGREGATE: str = 'aggregate'
_METRIC_TO_RAW_KEY: dict[str, str] = {'median_replan_count': 'replan_count', 'median_total_tokens': 'total_tokens', 'median_elapsed_seconds': 'elapsed_seconds', 'median_repair_cycles': 'architecture_cycles'}

def _is_completed_not_gapped(task: dict[str, Any]) -> bool:
    """Return True if the task status starts with 'COMPLETED' and is not a gapped status."""
    status: str = task['status']
    return status.startswith('COMPLETED') and status not in GAPPED_STATUSES

def _compute_group_metrics(tasks: list[dict[str, Any]]) -> dict[str, float]:
    """Compute the five declared metrics from a group of task dicts."""
    if not tasks:
        return {m: 0.0 for m in _METRIC_KEYS}
    result: dict[str, float] = {}
    for metric_key, raw_key in _METRIC_TO_RAW_KEY.items():
        values = [t[raw_key] for t in tasks]
        result[metric_key] = statistics.median(values)
    completed_count = sum((1 for t in tasks if t['status'].startswith('COMPLETED')))
    result['completion_rate'] = completed_count / len(tasks)
    return result

def _determine_status_group(status: str) -> str:
    """Return the status_group label for a task status string."""
    if status.startswith('COMPLETED') and status not in GAPPED_STATUSES:
        return 'completed'
    if status in GAPPED_STATUSES:
        return 'gapped'
    return 'failed'

def run() -> None:
    """Entrypoint: loads per-task benchmark records via load_tasks(), computes global aggregate metrics via aggregate_metrics(), computes per-dataset per-status-group comparisons via compare_status_groups(), identifies disproportionately costly tasks via find_disproportionate(), writes results.csv and tasks_detail.csv in the workspace root."""
    all_tasks = load_tasks()
    comparisons = compare_status_groups(all_tasks)
    disprop = find_disproportionate(all_tasks)
    disprop_ids: set[str] = {t['task_id'] for t in disprop}
    rows: list[dict[str, str]] = []
    if all_tasks:
        agg = aggregate_metrics(all_tasks)
        rows.append({'method': _METHOD_AGGREGATE, 'metric': '', 'value': '', 'std_dev': '', 'n_runs': str(len(all_tasks)), 'setting': ''})
        for mk in _METRIC_KEYS:
            rows.append({'method': _METHOD_AGGREGATE, 'metric': mk, 'value': str(agg[mk]), 'std_dev': '', 'n_runs': str(len(all_tasks)), 'setting': ''})
        for dataset in DATASET_LEVELS:
            dataset_tasks = [t for t in all_tasks if t.get('dataset') == dataset]
            if not dataset_tasks:
                continue
            ds_agg = aggregate_metrics(dataset_tasks)
            for mk in _METRIC_KEYS:
                rows.append({'method': _METHOD_AGGREGATE, 'metric': mk, 'value': str(ds_agg[mk]), 'std_dev': '', 'n_runs': str(len(dataset_tasks)), 'setting': f'dataset={dataset}'})
            completed_tasks = [t for t in dataset_tasks if _is_completed_not_gapped(t)]
            comp_metrics = _compute_group_metrics(completed_tasks)
            for mk in _METRIC_KEYS:
                rows.append({'method': _METHOD_COMPLETED, 'metric': mk, 'value': str(comp_metrics[mk]), 'std_dev': '', 'n_runs': str(len(completed_tasks)), 'setting': f'dataset={dataset}'})
            gapped_tasks = [t for t in dataset_tasks if t['status'] in GAPPED_STATUSES]
            gapped_metrics = _compute_group_metrics(gapped_tasks)
            for mk in _METRIC_KEYS:
                rows.append({'method': _METHOD_GAPPED, 'metric': mk, 'value': str(gapped_metrics[mk]), 'std_dev': '', 'n_runs': str(len(gapped_tasks)), 'setting': f'dataset={dataset}'})
        for level in REPLAN_COUNT_LEVELS:
            filtered = [t for t in all_tasks if t['replan_count'] <= level]
            if not filtered:
                continue
            for mk in _METRIC_KEYS:
                subset_agg = aggregate_metrics(filtered)
                rows.append({'method': _METHOD_AGGREGATE, 'metric': mk, 'value': str(subset_agg[mk]), 'std_dev': '', 'n_runs': str(len(filtered)), 'setting': f'replan_count={level}'})
        for level in REPAIR_CYCLES_LEVELS:
            filtered = [t for t in all_tasks if t['architecture_cycles'] <= level]
            if not filtered:
                continue
            for mk in _METRIC_KEYS:
                subset_agg = aggregate_metrics(filtered)
                rows.append({'method': _METHOD_AGGREGATE, 'metric': mk, 'value': str(subset_agg[mk]), 'std_dev': '', 'n_runs': str(len(filtered)), 'setting': f'repair_cycles={level}'})
    fieldnames = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open(RESULTS_CSV_PATH, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    detail_fieldnames = ['task_id', 'dataset', 'status', 'status_group', 'total_tokens', 'elapsed_seconds', 'is_disproportionate']
    detail_rows: list[dict[str, str]] = []
    for t in all_tasks:
        status_group = _determine_status_group(t['status'])
        detail_rows.append({'task_id': t['task_id'], 'dataset': t['dataset'], 'status': t['status'], 'status_group': status_group, 'total_tokens': str(t['total_tokens']), 'elapsed_seconds': str(t['elapsed_seconds']), 'is_disproportionate': str(t['task_id'] in disprop_ids)})
    with open(TASKS_DETAIL_CSV_PATH, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.DictWriter(fh, fieldnames=detail_fieldnames)
        writer.writeheader()
        writer.writerows(detail_rows)
