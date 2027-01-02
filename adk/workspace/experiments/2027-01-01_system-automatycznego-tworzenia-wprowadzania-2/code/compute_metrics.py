"""Aggregates per-task records from load_benchmarks into dataset-level summary metrics (medians and completion rate)."""
from parameters import COMPLETED_STATUSES
import statistics
from typing import Any
_COMPLETED_PREFIX: str = 'COMPLETED'

def aggregate_metrics(tasks: list[dict[str, Any]]) -> dict[str, float]:
    """Computes dataset-level aggregate metrics from a list of normalised task dicts (as returned by load_tasks()). Groups all tasks together (no per-dataset split) and returns a dict with exactly five keys: 'median_replan_count' (float, median of 'replan_count' across all tasks, 0.0 if empty), 'median_total_tokens' (float, median of 'total_tokens', 0.0 if empty), 'median_elapsed_seconds' (float, median of 'elapsed_seconds', 0.0 if empty), 'median_repair_cycles' (float, median of 'architecture_cycles', 0.0 if empty), 'completion_rate' (float in [0.0, 1.0], fraction of tasks whose 'status' starts with any of the COMPLETED_STATUSES prefixes; 0.0 if the input list is empty). Median is computed via statistics.median on the extracted numeric values. Deterministic: two calls with the same input list return the same dict."""
    if not tasks:
        return {'median_replan_count': 0.0, 'median_total_tokens': 0.0, 'median_elapsed_seconds': 0.0, 'median_repair_cycles': 0.0, 'completion_rate': 0.0}
    replan_counts = [t['replan_count'] for t in tasks]
    total_tokens = [t['total_tokens'] for t in tasks]
    elapsed_seconds = [t['elapsed_seconds'] for t in tasks]
    repair_cycles = [t['architecture_cycles'] for t in tasks]
    completed_count = sum((1 for t in tasks if str(t.get('status', '')).startswith(tuple(COMPLETED_STATUSES))))
    return {'median_replan_count': float(statistics.median(replan_counts)), 'median_total_tokens': float(statistics.median(total_tokens)), 'median_elapsed_seconds': float(statistics.median(elapsed_seconds)), 'median_repair_cycles': float(statistics.median(repair_cycles)), 'completion_rate': float(completed_count / len(tasks))}
