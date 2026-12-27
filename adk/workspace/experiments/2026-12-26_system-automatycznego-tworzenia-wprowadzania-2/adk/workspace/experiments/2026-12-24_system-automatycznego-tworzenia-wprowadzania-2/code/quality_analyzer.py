"""Extract and aggregate task-completion quality metrics (win_rate, F1, accuracy, suboptimality)
from each benchmark's results.csv rows, normalising across heterogeneous formats into a common
comparison table; benchmarks with no results rows yield N/A placeholders."""
from __future__ import annotations
import statistics
from typing import Any
from adk_params import BENCHMARK_TASKS
from adk.tools.verification.results_format import aggregate_rows, row_key
QUALITY_METRIC_NAMES: list[str] = ['win_rate', 'f1_score', 'accuracy', 'suboptimality', 'avg_reward', 'success_rate', 'reward_mean', 'mean_reward']

def _safe_float(val: Any) -> float | None:
    """Convert val to float, returning None on failure."""
    if val is None:
        return None
    try:
        return float(val)
    except (TypeError, ValueError):
        return None

def _safe_int(val: Any, default: int=1) -> int:
    """Convert val to int, returning default on failure."""
    if val is None:
        return default
    try:
        return int(val)
    except (TypeError, ValueError):
        return default

def _parse_aggregated_row(row: dict[str, Any]) -> dict[str, Any] | None:
    """Parse a single aggregated row dict into normalised form, or None if unparseable."""
    value_float = _safe_float(row.get('value'))
    if value_float is None:
        return None
    return {'method': str(row.get('method', '')), 'metric': str(row.get('metric', '')), 'setting': str(row.get('setting', '')), 'value': value_float, 'std_dev': _safe_float(row.get('std_dev')), 'n_runs': _safe_int(row.get('n_runs'))}

def compute_quality_metrics(task_data: list[tuple[str, list[dict[str, Any]]]]) -> dict[str, dict[str, Any]]:
    """Return a dict keyed by task_id (from BENCHMARK_TASKS) with aggregated quality metrics.

    Each value contains 'task_id', 'quality_metrics' (metric name to float or None),
    'method_count', 'aggregate_count', and 'has_results'.
    """
    task_rows_map: dict[str, list[dict[str, Any]]] = dict(task_data)
    result: dict[str, dict[str, Any]] = {}
    for task_id in BENCHMARK_TASKS:
        raw_rows = task_rows_map.get(task_id, [])
        empty_entry: dict[str, Any] = {'task_id': task_id, 'quality_metrics': {m: None for m in QUALITY_METRIC_NAMES}, 'method_count': 0, 'aggregate_count': 0, 'has_results': False}
        if not raw_rows:
            result[task_id] = empty_entry
            continue
        aggregate_only = [row for row in raw_rows if not row.get('setting', '')]
        agg = aggregate_rows(aggregate_only)
        if not agg:
            result[task_id] = empty_entry
            continue
        methods: set[str] = set()
        for row in agg:
            method = row.get('method', '')
            if isinstance(method, str) and method:
                methods.add(method)
        metric_values: dict[str, list[float]] = {m: [] for m in QUALITY_METRIC_NAMES}
        for row in agg:
            metric_raw = row.get('metric', '')
            if not isinstance(metric_raw, str):
                continue
            metric_lower = metric_raw.lower().strip()
            if metric_lower not in metric_values:
                continue
            value_float = _safe_float(row.get('value'))
            if value_float is None:
                continue
            metric_values[metric_lower].append(value_float)
        quality_metrics: dict[str, float | None] = {}
        for metric_name in QUALITY_METRIC_NAMES:
            values = metric_values[metric_name]
            quality_metrics[metric_name] = statistics.mean(values) if values else None
        result[task_id] = {'task_id': task_id, 'quality_metrics': quality_metrics, 'method_count': len(methods), 'aggregate_count': len(agg), 'has_results': True}
    return result

def normalize_metrics(raw_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Normalise raw tidy CSV row dicts into aggregate rows with typed value fields.

    Drops rows whose value cannot be parsed as float. Returns empty list when
    raw_rows is empty or contains no parseable numeric values.
    """
    if not raw_rows:
        return []
    parsed: list[dict[str, Any]] = []
    for row in raw_rows:
        value_float = _safe_float(row.get('value'))
        if value_float is None:
            continue
        parsed.append({'method': str(row.get('method', '')), 'metric': str(row.get('metric', '')), 'setting': str(row.get('setting', '')), 'value': value_float, 'std_dev': _safe_float(row.get('std_dev')), 'n_runs': _safe_int(row.get('n_runs'))})
    if not parsed:
        return []
    aggregated = aggregate_rows(parsed)
    result: list[dict[str, Any]] = []
    for row in aggregated:
        parsed_row = _parse_aggregated_row(row)
        if parsed_row is not None:
            result.append(parsed_row)
    return result
