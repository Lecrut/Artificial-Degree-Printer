"""Entrypoint that orchestrates the full analysis pipeline: loads benchmark data, computes complexity and quality metrics, correlation, category breakdowns, threshold comparison, and writes results.csv in the workspace root with correct metric names; benchmarks with no quality data get empty-string values for quality metrics rather than arbitrary fallbacks."""
import csv
import json
import math
import statistics
from pathlib import Path
from typing import Any
from adk_params import BENCHMARK_TASKS, COMPLEXITY_THRESHOLD
from benchmark_loader import load_all_results, load_all_events, load_all_blueprints, BENCHMARKS_DIR
from complexity_analyzer import compute_complexity_metrics, aggregate_by_category
from quality_analyzer import compute_quality_metrics
from correlation_analyzer import compute_correlation, compare_by_category, compare_to_threshold
from adk.tools.verification.results_format import RESULTS_COLUMNS

RESULTS_CSV_PATH: str = 'results.csv'
AGGREGATE_METRIC: str = 'composite_complexity_score'
COMPLETION_METRIC: str = 'task_completion_rate'
REPAIR_METRIC: str = 'repair_ratio'
METHOD_NAME: str = 'adk_harness'
BASELINE_NAME: str = 'complexity_threshold'


def run() -> None:
    """Orchestrate the full analysis pipeline and write results.csv in the workspace root."""
    results_data = load_all_results()
    events_data = load_all_events()
    blueprints_data = load_all_blueprints()
    events_map: dict[str, list[dict[str, Any]]] = dict(events_data)
    blueprints_map: dict[str, dict[str, Any]] = dict(blueprints_data)

    complexity_input: list[tuple[str, dict[str, Any], list[dict[str, Any]]]] = []
    for tid in BENCHMARK_TASKS:
        complexity_input.append((tid, blueprints_map.get(tid, {}), events_map.get(tid, [])))
    complexity_data: list[dict[str, Any]] = [compute_complexity_metrics(item) for item in complexity_input]
    quality_data = compute_quality_metrics(results_data)
    corr_result = compute_correlation(complexity_data, quality_data)
    cat_corr = compare_by_category(complexity_data, quality_data)
    threshold_result = compare_to_threshold(complexity_data, quality_data, COMPLEXITY_THRESHOLD)
    cat_agg = aggregate_by_category(complexity_input)

    rows: list[dict[str, str]] = []
    repair_ratios: list[float] = []
    completion_rates_available: list[float] = []

    for cd in complexity_data:
        task_id = cd['task_id']
        setting = f'task_id={task_id}'
        rows.append({'method': METHOD_NAME, 'metric': AGGREGATE_METRIC, 'value': str(cd['composite_complexity_score']), 'std_dev': '', 'n_runs': '1', 'setting': setting})

        task_count: int = cd.get('process_task_count', 0)
        repair_count: int = cd.get('process_repair_count', 0)

        if task_count > 0:
            ratio: float = repair_count / task_count
        else:
            ratio = 0.0

        repair_ratios.append(ratio)
        rows.append({'method': METHOD_NAME, 'metric': REPAIR_METRIC, 'value': str(ratio), 'std_dev': '', 'n_runs': '1', 'setting': setting})

        qd = quality_data.get(task_id, {})
        has_results: bool = qd.get('has_results', False)
        cr_str = ''
        if has_results:
            cr_val = qd.get(COMPLETION_METRIC)
            if cr_val is None:
                qm = qd.get('quality_metrics', {})
                cr_val = qm.get(COMPLETION_METRIC)
            if cr_val is not None:
                cr_float = float(cr_val)
                completion_rates_available.append(cr_float)
                cr_str = str(cr_float)
        rows.append({'method': METHOD_NAME, 'metric': COMPLETION_METRIC, 'value': cr_str, 'std_dev': '', 'n_runs': '1', 'setting': setting})

    for category, cat_data in cat_agg.items():
        rows.append({'method': category, 'metric': AGGREGATE_METRIC, 'value': str(cat_data.get('mean_composite_complexity_score', 0.0)), 'std_dev': '', 'n_runs': '1', 'setting': ''})
        rows.append({'method': category, 'metric': 'total_structural_def_count', 'value': str(cat_data.get('total_structural_def_count', 0)), 'std_dev': '', 'n_runs': '1', 'setting': ''})
        rows.append({'method': category, 'metric': 'total_process_task_count', 'value': str(cat_data.get('total_process_task_count', 0)), 'std_dev': '', 'n_runs': '1', 'setting': ''})
        rows.append({'method': category, 'metric': 'total_process_repair_count', 'value': str(cat_data.get('total_process_repair_count', 0)), 'std_dev': '', 'n_runs': '1', 'setting': ''})

    for category, cat_data in cat_corr.items():
        benchmark_count = str(cat_data.get('benchmark_count', 0))
        rows.append({'method': category, 'metric': AGGREGATE_METRIC, 'value': str(cat_data.get('mean_complexity_score', 0.0)), 'std_dev': '', 'n_runs': benchmark_count, 'setting': ''})
        mean_cr = cat_data.get('mean_completion_rate')
        rows.append({'method': category, 'metric': COMPLETION_METRIC, 'value': str(mean_cr) if mean_cr is not None else '', 'std_dev': '', 'n_runs': benchmark_count, 'setting': ''})

    n_paired = corr_result.get('n_paired', 0)
    for metric_name in ('pearson_r', 'pearson_p', 'spearman_r', 'spearman_p', 'n_paired'):
        val = corr_result.get(metric_name)
        rows.append({'method': METHOD_NAME, 'metric': metric_name, 'value': str(val) if val is not None else '', 'std_dev': '', 'n_runs': str(n_paired), 'setting': ''})

    rows.append({'method': METHOD_NAME, 'metric': 'hypothesis_status', 'value': str(threshold_result.get('hypothesis_status', 'inconclusive')), 'std_dev': '', 'n_runs': '1', 'setting': ''})
    rows.append({'method': BASELINE_NAME, 'metric': AGGREGATE_METRIC, 'value': str(COMPLEXITY_THRESHOLD), 'std_dev': '', 'n_runs': '1', 'setting': ''})

    all_scores = [cd['composite_complexity_score'] for cd in complexity_data]
    rows.append({'method': METHOD_NAME, 'metric': AGGREGATE_METRIC, 'value': str(_safe_mean(all_scores)), 'std_dev': str(_safe_stdev(all_scores)), 'n_runs': str(len(all_scores)), 'setting': ''})
    rows.append({'method': METHOD_NAME, 'metric': REPAIR_METRIC, 'value': str(_safe_mean(repair_ratios)), 'std_dev': str(_safe_stdev(repair_ratios)), 'n_runs': str(len(repair_ratios)), 'setting': ''})
    rows.append({'method': METHOD_NAME, 'metric': COMPLETION_METRIC, 'value': str(_safe_mean(completion_rates_available)) if completion_rates_available else '', 'std_dev': str(_safe_stdev(completion_rates_available)) if completion_rates_available else '', 'n_runs': str(len(completion_rates_available)), 'setting': ''})

    results_path = Path(RESULTS_CSV_PATH)
    fieldnames = list(RESULTS_COLUMNS)
    with open(results_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _safe_mean(values: list[float]) -> float:
    """Return mean, or 0.0 when empty or non-finite."""
    if not values:
        return 0.0
    result = statistics.mean(values)
    return 0.0 if math.isinf(result) or math.isnan(result) else result


def _safe_stdev(values: list[float]) -> float:
    """Return stdev, or 0.0 when insufficient data or non-finite."""
    if len(values) <= 1:
        return 0.0
    try:
        result = statistics.stdev(values)
    except statistics.StatisticsError:
        return 0.0
    return 0.0 if math.isinf(result) or math.isnan(result) else result


def _is_finite(value: float) -> bool:
    """Return True when value is neither NaN nor infinite."""
    return not math.isinf(value) and (not math.isnan(value))
