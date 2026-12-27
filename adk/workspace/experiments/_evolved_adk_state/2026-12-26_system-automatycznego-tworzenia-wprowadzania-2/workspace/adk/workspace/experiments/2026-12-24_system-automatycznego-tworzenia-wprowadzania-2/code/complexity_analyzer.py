"""Compute a composite code-complexity score from structural proxies (blueprint modules, hypergraph files) and process-level proxies (events task/failure/repair counts), and aggregate per-category breakdowns for downstream correlation analysis."""
from typing import Any
from adk_params import STRUCTURAL_WEIGHT, PROCESS_WEIGHT
DEFAULT_MODULE_COUNT: int = 0
DEFAULT_MODULE_LINE_COUNT: float = 0.0
DEFAULT_PRIVATE_RATIO: float = 0.0
DEFAULT_TASK_COUNT: int = 0
DEFAULT_FAILURE_COUNT: int = 0
DEFAULT_REPAIR_ITERATIONS: int = 0
DEFAULT_COMPOSITE_SCORE: float = 0.0
_CAP_MODULES: float = 100.0
_CAP_DEFS: float = 500.0
_CAP_EVENTS: float = 500.0

def compute_complexity_metrics(task_data: tuple[str, dict[str, Any], list[dict[str, Any]]]) -> dict[str, Any]:
    """Compute a composite code-complexity score for a single benchmark from its blueprint and events."""
    task_id, blueprint, events = task_data
    interfaces = blueprint.get('interfaces', {})
    if isinstance(interfaces, dict):
        module_count = len(interfaces)
    elif isinstance(interfaces, list):
        module_count = len(interfaces)
    else:
        module_count = 0
    if isinstance(interfaces, dict):
        def_count, pub_count, sym_count = _count_def_symbols(interfaces)
    elif isinstance(interfaces, list):
        def_count = 0
        pub_count = 0
        sym_count = 0
        for item in interfaces:
            if isinstance(item, dict) and 'name' in item:
                sym_count += 1
                if item.get('public', False):
                    pub_count += 1
                if item.get('kind') in ('function', 'class'):
                    def_count += 1
            elif isinstance(item, dict):
                sub_ifaces = item.get('interfaces', {})
                if isinstance(sub_ifaces, dict):
                    d, p, s = _count_def_symbols(sub_ifaces)
                    def_count += d
                    pub_count += p
                    sym_count += s
    else:
        def_count = 0
        pub_count = 0
        sym_count = 0
    public_ratio = pub_count / sym_count if sym_count > 0 else DEFAULT_PRIVATE_RATIO
    structural_module_count = int(module_count)
    structural_def_count = int(def_count)
    structural_public_ratio = float(public_ratio)
    task_count, failure_count, repair_count = _classify_events(events)
    process_task_count = int(task_count)
    process_failure_count = int(failure_count)
    process_repair_count = int(repair_count)
    norm_module = _normalize(float(structural_module_count), _CAP_MODULES)
    norm_def = _normalize(float(structural_def_count), _CAP_DEFS)
    norm_public = _normalize(structural_public_ratio, 1.0)
    if module_count > 0 or def_count > 0:
        structural_subscore = (norm_module + norm_def + norm_public) / 3.0
    else:
        structural_subscore = 0.0
    norm_task = _normalize(float(process_task_count), _CAP_EVENTS)
    norm_failure = _normalize(float(process_failure_count), _CAP_EVENTS)
    norm_repair = _normalize(float(process_repair_count), _CAP_EVENTS)
    if task_count > 0 or failure_count > 0 or repair_count > 0:
        process_subscore = (norm_task + norm_failure + norm_repair) / 3.0
    else:
        process_subscore = 0.0
    composite = float(STRUCTURAL_WEIGHT * structural_subscore + PROCESS_WEIGHT * process_subscore)
    return {'task_id': task_id, 'structural_module_count': structural_module_count, 'structural_def_count': structural_def_count, 'structural_public_ratio': structural_public_ratio, 'process_task_count': process_task_count, 'process_failure_count': process_failure_count, 'process_repair_count': process_repair_count, 'structural_subscore': float(structural_subscore), 'process_subscore': float(process_subscore), 'composite_complexity_score': composite}

def aggregate_by_category(task_data: list[tuple[str, dict[str, Any], list[dict[str, Any]]]]) -> dict[str, Any]:
    """Group complexity metrics by benchmark category extracted from the task_id prefix."""
    import statistics
    categories: dict[str, list[str]] = {}
    for item in task_data:
        tid = item[0]
        cat = _extract_category(tid)
        categories.setdefault(cat, []).append(tid)
    result: dict[str, Any] = {}
    for cat, tids in categories.items():
        tasks_scores: list[float] = []
        total_def = 0
        total_task = 0
        total_repair = 0
        total_failure = 0
        for item in task_data:
            if item[0] in tids:
                metrics = compute_complexity_metrics(item)
                tasks_scores.append(metrics['composite_complexity_score'])
                total_def += metrics.get('structural_def_count', 0)
                total_task += metrics.get('process_task_count', 0)
                total_repair += metrics.get('process_repair_count', 0)
                total_failure += metrics.get('process_failure_count', 0)
        mean_score = float(statistics.mean(tasks_scores)) if tasks_scores else DEFAULT_COMPOSITE_SCORE
        result[cat] = {'tasks': tids, 'mean_composite_complexity_score': mean_score, 'total_structural_def_count': int(total_def), 'total_process_task_count': int(total_task), 'total_process_repair_count': int(total_repair), 'total_process_failure_count': int(total_failure)}
    return result

def _count_def_symbols(interfaces: dict[str, Any]) -> tuple[int, int, int]:
    """Count function and class symbols from the interfaces dict, returning (total_def_count, public_count, total_symbol_count).

    Each module's value is a list of symbol dicts with keys 'name', 'kind', 'public'.
    Counts entries where kind is 'function' or 'class' for total_def_count;
    total_symbol_count counts every symbol dict regardless of kind.
    """
    total_def_count: int = 0
    public_count: int = 0
    total_symbol_count: int = 0
    for _module_name, symbol_list in interfaces.items():
        if not isinstance(symbol_list, list):
            continue
        for symbol in symbol_list:
            if not isinstance(symbol, dict):
                continue
            total_symbol_count += 1
            if symbol.get('kind') in ('function', 'class'):
                total_def_count += 1
                if symbol.get('public', False):
                    public_count += 1
    return (total_def_count, public_count, total_symbol_count)

def _classify_events(events: list[dict[str, Any]]) -> tuple[int, int, int]:
    """Classify events into (task_count, failure_count, repair_count) by event type or action keywords.

    Checks repair keywords first and uses elif to prevent a single event from
    being counted as both a repair and a task/failure simultaneously.
    """
    task_count: int = 0
    failure_count: int = 0
    repair_count: int = 0
    for event in events:
        raw = str(event.get('event_type', event.get('type', event.get('action', '')))).lower()
        if any((kw in raw for kw in ('repair', 'retry', 'fix', 'rework'))):
            repair_count += 1
        elif any((kw in raw for kw in ('fail', 'error', 'reject'))):
            failure_count += 1
        elif any((kw in raw for kw in ('task', 'assign', 'dispatch', 'create_task'))):
            task_count += 1
    return (task_count, failure_count, repair_count)

def _normalize(value: float, cap: float) -> float:
    """Normalize a non-negative value to [0, 1] using log-based scaling so distinct counts yield distinct outputs."""
    if cap <= 0:
        return 0.0
    import math
    return min(math.log1p(value) / math.log1p(cap), 1.0)

def _extract_category(task_id: str) -> str:
    """Extract category token from task_id (e.g. '01_rl_tictactoe' -> 'rl')."""
    parts = task_id.split('_')
    if len(parts) >= 2:
        return parts[1]
    return task_id
