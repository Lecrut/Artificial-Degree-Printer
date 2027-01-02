"""Computes comparative statistics between completed and gapped task groups per dataset, and identifies disproportionately costly tasks."""
import statistics
from typing import Any
_COMPLETED_PREFIX: str = 'COMPLETED'
_GAPPED_STATUSES: tuple[str, ...] = ('COMPLETED_WITH_FAILURES', 'COMPLETED_WITH_GAPS')
_FAILED_STATUS: str = 'FAILED'
_METRIC_KEYS: tuple[str, ...] = ('replan_count', 'total_tokens', 'elapsed_seconds', 'architecture_cycles')
_DISPROPORTIONATE_MULTIPLIER: float = 3.0

def compare_status_groups(tasks: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """Splits *tasks* (as returned by load_tasks()) into three status groups per dataset: completed (status starts with 'COMPLETED' and is not in gapped statuses), gapped (status is exactly 'COMPLETED_WITH_FAILURES' or 'COMPLETED_WITH_GAPS'), and failed (status is exactly 'FAILED'). Datasets are determined by the 'dataset' key ('benchmarks' or 'ablation'). For each dataset, computes the median of each numeric metric ('replan_count', 'total_tokens', 'elapsed_seconds', 'architecture_cycles') for each group, plus the count of tasks in each group and the group count ratio of gapped median to completed median (or failed median to completed median; float('inf') if the completed median is zero, float('nan') if the completed group is empty). Returns a dict keyed by dataset name, whose value is a dict with keys 'completed', 'gapped', 'failed', each mapping to a dict with keys 'count' (int), and for each metric key a sub-dict with 'median' (float, 0.0 if the group is empty), and at the top level per dataset also 'ratio_gapped_to_completed' (dict[str, float]) and 'ratio_failed_to_completed' (dict[str, float]) where each key is one of the four metric names. Deterministic: two calls with the same input return equal dicts."""
    groups = _split_groups(tasks)
    result: dict[str, dict[str, Any]] = {}
    for dataset in sorted(groups.keys()):
        completed = _compute_medians(groups[dataset]['completed'])
        gapped = _compute_medians(groups[dataset]['gapped'])
        failed = _compute_medians(groups[dataset]['failed'])
        result[dataset] = {'completed': completed, 'gapped': gapped, 'failed': failed, 'ratio_gapped_to_completed': _compute_ratio(completed, gapped), 'ratio_failed_to_completed': _compute_ratio(completed, failed)}
    return result

def find_disproportionate(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Identifies disproportionately costly tasks: tasks whose 'total_tokens' exceeds _DISPROPORTIONATE_MULTIPLIER times the median total_tokens of the completed group (tasks whose status starts with 'COMPLETED' and is not a gapped status), and whose status is gapped or failed. The median is computed from total_tokens values of the completed group only. If the completed group is empty or its median total_tokens is zero, returns an empty list. Returns a list of the original task dicts (unchanged) sorted by 'total_tokens' descending. Each returned dict retains all keys from load_tasks() output. Deterministic: two calls with the same input return the same list."""
    groups = _split_groups(tasks)
    results: list[dict[str, Any]] = []
    for dataset, group_data in groups.items():
        completed_tokens = [float(t.get('total_tokens', 0)) for t in group_data['completed']]
        if not completed_tokens:
            continue
        median_tokens = statistics.median(completed_tokens)
        if median_tokens == 0.0:
            continue
        threshold = _DISPROPORTIONATE_MULTIPLIER * median_tokens
        for task in group_data['gapped'] + group_data['failed']:
            if float(task.get('total_tokens', 0)) > threshold:
                results.append(task)
    results.sort(key=lambda t: float(t.get('total_tokens', 0)), reverse=True)
    return results

def _split_groups(tasks: list[dict[str, Any]]) -> dict[str, dict[str, list[dict[str, Any]]]]:
    """Partitions tasks into completed/gapped/failed groups per dataset."""
    from parameters import GAPPED_STATUSES
    groups: dict[str, dict[str, list[dict[str, Any]]]] = {}
    for task in tasks:
        dataset: str = task.get('dataset', 'unknown')
        if dataset not in groups:
            groups[dataset] = {'completed': [], 'gapped': [], 'failed': []}
        status: str = task.get('status', '')
        if status in GAPPED_STATUSES:
            groups[dataset]['gapped'].append(task)
        elif status == _FAILED_STATUS:
            groups[dataset]['failed'].append(task)
        elif status.startswith(_COMPLETED_PREFIX):
            groups[dataset]['completed'].append(task)
    return groups

def _compute_medians(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Computes count and per-metric median for a group of tasks."""
    result: dict[str, Any] = {'count': len(tasks)}
    for key in _METRIC_KEYS:
        values: list[float] = [float(t.get(key, 0)) for t in tasks]
        result[key] = {'median': statistics.median(values) if values else 0.0}
    return result

def _compute_ratio(completed: dict[str, Any], other: dict[str, Any]) -> dict[str, float]:
    """Computes per-metric ratio of *other* median to *completed* median."""
    ratios: dict[str, float] = {}
    if completed['count'] == 0:
        for key in _METRIC_KEYS:
            ratios[key] = float('nan')
    else:
        for key in _METRIC_KEYS:
            base: float = completed[key]['median']
            if base == 0.0:
                ratios[key] = float('inf')
            else:
                ratios[key] = other[key]['median'] / base
    return ratios
