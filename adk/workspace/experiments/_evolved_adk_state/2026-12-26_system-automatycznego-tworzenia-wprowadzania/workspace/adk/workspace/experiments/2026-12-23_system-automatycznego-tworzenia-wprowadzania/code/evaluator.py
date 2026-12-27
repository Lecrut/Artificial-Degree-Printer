"""Aggregates per-task results from both baseline and ADK methods across all benchmark tasks, complexity levels and seeds into tidy results.csv rows with method, metric, value, std_dev, n_runs, and setting columns, including simulator fidelity computed from production outcome comparisons."""
import csv
import os
import statistics
from typing import Any

RESULT_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
BASELINE_METHOD: str = 'linear_pipeline'
ADK_METHOD: str = 'adk_harness'
METRIC_NAMES: list[str] = ['task_success_rate', 'mean_repair_cycles', 'throughput_tasks_per_minute', 'simulator_fidelity']
FIDELITY_METRIC: str = 'simulator_fidelity'

def aggregate_all_results(baseline_results: list[dict[str, Any]], adk_results: list[dict[str, Any]], fidelity_results: list[dict[str, Any]]) -> list[dict[str, str]]:
    """Aggregates per-seed pipeline results from both methods and fidelity comparison results into a flat list of tidy result-row dicts."""
    if not baseline_results and (not adk_results) and (not fidelity_results):
        return []
    rows: list[dict[str, str]] = []
    core_metrics = ['task_success_rate', 'mean_repair_cycles', 'throughput_tasks_per_minute']
    _collect_core_metrics(baseline_results, BASELINE_METHOD, core_metrics, rows)
    _collect_core_metrics(adk_results, ADK_METHOD, core_metrics, rows)
    fidelity_by_level: dict[int, list[float]] = {}
    for seed_result in fidelity_results:
        if isinstance(seed_result, dict) and 'task_results' in seed_result:
            level = int(seed_result.get('complexity_level', 0))
            for task_comparison in seed_result.get('task_results', []):
                fidelity_by_level.setdefault(level, []).append(float(task_comparison['fidelity_score']))
        elif isinstance(seed_result, list):
            for task_comparison in seed_result:
                level = int(task_comparison.get('complexity_level', 0))
                fidelity_by_level.setdefault(level, []).append(float(task_comparison['fidelity_score']))
        elif isinstance(seed_result, dict) and 'fidelity_score' in seed_result:
            level = int(seed_result.get('complexity_level', 0))
            fidelity_by_level.setdefault(level, []).append(float(seed_result['fidelity_score']))
    if fidelity_by_level:
        for level in sorted(fidelity_by_level):
            vals = fidelity_by_level[level]
            mean_val = statistics.mean(vals)
            std_val = statistics.stdev(vals) if len(vals) > 1 else 0.0
            rows.append({'method': ADK_METHOD, 'metric': FIDELITY_METRIC, 'value': f'{mean_val:.4f}', 'std_dev': f'{std_val:.4f}', 'n_runs': str(len(vals)), 'setting': f'complexity_level={level}'})
        all_vals: list[float] = [v for vals in fidelity_by_level.values() for v in vals]
        mean_agg = statistics.mean(all_vals)
        std_agg = statistics.stdev(all_vals) if len(all_vals) > 1 else 0.0
        rows.append({'method': ADK_METHOD, 'metric': FIDELITY_METRIC, 'value': f'{mean_agg:.4f}', 'std_dev': f'{std_agg:.4f}', 'n_runs': str(len(all_vals)), 'setting': ''})
    return rows

def compute_summary_statistics(results_list: list[dict[str, str]]) -> dict[str, Any]:
    """Computes high-level summary statistics from a list of result-row dicts as produced by aggregate_all_results."""
    if not results_list:
        return {'n_methods': 0, 'n_metrics': 0, 'n_settings': 0, 'n_total_rows': 0, 'best_method_by_metric': {}}
    methods: set[str] = set()
    metrics: set[str] = set()
    settings: set[str] = set()
    agg_values: dict[tuple[str, str], list[float]] = {}
    for row in results_list:
        method = row['method']
        metric = row['metric']
        setting = row['setting']
        methods.add(method)
        metrics.add(metric)
        if setting:
            settings.add(setting)
        if not setting:
            agg_values.setdefault((metric, method), []).append(float(row['value']))
    best_method_by_metric: dict[str, str] = {}
    metrics_seen: set[str] = set()
    for metric, method in agg_values:
        metrics_seen.add(metric)
    for metric in sorted(metrics_seen):
        candidates: list[tuple[float, str]] = []
        for (m, method_name), vals in agg_values.items():
            if m == metric:
                candidates.append((statistics.mean(vals), method_name))
        if candidates:
            best_mean = max((c[0] for c in candidates))
            best_methods_for_metric = sorted([c[1] for c in candidates if c[0] == best_mean])
            best_method_by_metric[metric] = best_methods_for_metric[0]
    return {'n_methods': len(methods), 'n_metrics': len(metrics), 'n_settings': len(settings), 'n_total_rows': len(results_list), 'best_method_by_metric': best_method_by_metric}

def write_results_csv(rows: list[dict[str, str]], output_path: str) -> None:
    """Writes the given result rows to a CSV file at output_path with the column order declared by RESULT_COLUMNS."""
    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(RESULT_COLUMNS)
        for row in rows:
            writer.writerow([row[col] for col in RESULT_COLUMNS])

def _extract_task_list(pipeline_result: dict[str, Any]) -> list[dict[str, Any]]:
    """Extracts the per-task list from a pipeline-level result dict."""
    return pipeline_result.get('task_results', [])

def _get_complexity_level(task_result: dict[str, Any]) -> int:
    """Returns the complexity level from a per-task dict or its parent."""
    return int(task_result.get('complexity_level', 0))

def _collect_core_metrics(results: list[dict[str, Any]], method_name: str, metric_names: list[str], out_rows: list[dict[str, str]]) -> None:
    """Collects core metric observations and appends per-level and aggregate rows."""
    if not results:
        return
    observations: dict[tuple[str, int], list[float]] = {}
    for seed_result in results:
        pipeline_level = int(seed_result.get('complexity_level', 0))
        task_results = seed_result.get('task_results', [])
        if not task_results and 'success' in seed_result:
            task_results = [seed_result]
        for task_result in task_results:
            level = int(task_result.get('complexity_level', pipeline_level))
            success_val = 1.0 if task_result.get('success', False) else 0.0
            observations.setdefault(('task_success_rate', level), []).append(success_val)
            repair_val = float(task_result.get('repair_cycles', 0))
            observations.setdefault(('mean_repair_cycles', level), []).append(repair_val)
            elapsed = task_result.get('elapsed_s', 0.0)
            if elapsed and elapsed > 0.0:
                throughput_val = 1.0 / (elapsed / 60.0)
            else:
                throughput_val = 0.0
            observations.setdefault(('throughput_tasks_per_minute', level), []).append(throughput_val)
    for metric_name in metric_names:
        levels_for_metric = {level for m, level in observations if m == metric_name}
        for level in sorted(levels_for_metric):
            vals = observations[metric_name, level]
            mean_val = statistics.mean(vals)
            std_val = statistics.stdev(vals) if len(vals) > 1 else 0.0
            out_rows.append({'method': method_name, 'metric': metric_name, 'value': f'{mean_val:.4f}', 'std_dev': f'{std_val:.4f}', 'n_runs': str(len(vals)), 'setting': f'complexity_level={level}'})
        all_vals: list[float] = []
        for (m, lv), vals in observations.items():
            if m == metric_name:
                all_vals.extend(vals)
        if all_vals:
            mean_agg = statistics.mean(all_vals)
            std_agg = statistics.stdev(all_vals) if len(all_vals) > 1 else 0.0
            out_rows.append({'method': method_name, 'metric': metric_name, 'value': f'{mean_agg:.4f}', 'std_dev': f'{std_agg:.4f}', 'n_runs': str(len(all_vals)), 'setting': ''})
