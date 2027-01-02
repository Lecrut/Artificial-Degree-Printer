"""Holds every research parameter, factor levels, smoke overrides and display labels for the benchmark analysis experiment."""
import pandas as pd
from pathlib import Path

_DATASET_LEVELS: list[str] = ['benchmarks', 'ablation']
SMOKE_OVERRIDES: dict[str, int] = {}
LABELS: dict[str, str] = {
    'median_replan_count': 'Mediana liczby przeplanowań',
    'median_total_tokens': 'Mediana zużycia tokenów',
    'median_elapsed_seconds': 'Mediana czasu wykonania [s]',
    'median_repair_cycles': 'Mediana cykli naprawczych',
    'completion_rate': 'Wskaźnik ukończenia',
    'completed': 'Zadania zakończone pomyślnie',
    'gapped': 'Zadania zakończone z lukami',
    'benchmarks': 'Pełny benchmark',
    'ablation': 'Ablacja',
    'COMPLETED': 'Zadania zakończone pomyślnie',
    'COMPLETED_WITH_GAPS': 'Zadania zakończone z lukami',
    'COMPLETED_WITH_FAILURES': 'Zadania zakończone z niepowodzeniami',
    'FAILED': 'Zadania nieudane',
    'dataset': 'Zestaw',
    'status': 'Status',
    'value': 'Wartość',
    'metric': 'Metryka',
    'method': 'Metoda',
}
DATASET_LEVELS: list[str] = _DATASET_LEVELS
COMPLETED_STATUSES: list[str] = ['COMPLETED']
GAPPED_STATUSES: list[str] = ['COMPLETED_WITH_GAPS', 'COMPLETED_WITH_FAILURES']
REPLAN_COUNT_LEVELS: list[int] = [0, 1, 2]
REPAIR_CYCLES_LEVELS: list[int] = [0, 1, 2]

_WORKSPACE_ROOT: Path = Path(__file__).resolve().parent
_SUMMARY_PATHS: dict[str, Path] = {
    'benchmarks': _WORKSPACE_ROOT / 'adk' / 'workspace' / 'benchmarks' / 'benchmark_summary.json',
    'ablation': _WORKSPACE_ROOT / 'adk' / 'workspace' / 'ablation' / 'benchmark_summary.json',
}
_TOKEN_FIELDS: dict[str, str] = {
    'total_prompt_tokens': 'median_prompt_tokens',
    'total_completion_tokens': 'median_completion_tokens',
}
_TIME_FIELD: str = 'total_elapsed_seconds'
_REPLAN_KEY: str = 'replan_count'
_REPAIR_KEY: str = 'repair_cycles'
_ALL_STATUSES: list[str] = COMPLETED_STATUSES + GAPPED_STATUSES + ['FAILED']


def _extract_task_list(raw: dict[str, object]) -> list[dict[str, object]]:
    """Extract the task list from a benchmark summary dictionary."""
    tasks = raw.get('tasks')
    if isinstance(tasks, list):
        return [t for t in tasks if isinstance(t, dict)]
    return []


def _load_dataset(dataset: str) -> dict[str, object]:
    """Load and return the top-level summary dict for a single dataset."""
    path = _SUMMARY_PATHS.get(dataset)
    if path is None or not path.exists():
        return {}
    raw: object = pd.read_json(str(path), typ='series').iloc[0]
    if isinstance(raw, dict):
        return raw
    return {}


def _compute_metrics(raw: dict[str, object]) -> dict[str, float]:
    """Compute per-task metrics from a loaded benchmark summary dictionary."""
    tasks = _extract_task_list(raw)
    n_total: int = len(tasks)
    if n_total == 0:
        return {
            'median_replan_count': 0.0,
            'median_total_tokens': 0.0,
            'median_elapsed_seconds': 0.0,
            'median_repair_cycles': 0.0,
            'completion_rate': 0.0,
            'median_prompt_tokens': 0.0,
            'median_completion_tokens': 0.0,
        }

    replan_vals: list[float] = []
    token_vals: list[float] = []
    time_vals: list[float] = []
    repair_vals: list[float] = []
    completed_count: int = 0

    for task in tasks:
        rc = task.get(_REPLAN_KEY)
        if isinstance(rc, (int, float)):
            replan_vals.append(float(rc))

        tt = task.get('total_tokens')
        if isinstance(tt, (int, float)) and tt > 0:
            token_vals.append(float(tt))

        te = task.get(_TIME_FIELD)
        if isinstance(te, (int, float)) and te > 0:
            time_vals.append(float(te))

        rcyc = task.get(_REPAIR_KEY)
        if isinstance(rcyc, (int, float)):
            repair_vals.append(float(rcyc))

        status = task.get('status')
        if isinstance(status, str) and status in _ALL_STATUSES:
            completed_count += 1

    return {
        'median_replan_count': float(sorted(replan_vals)[len(replan_vals) // 2]) if replan_vals else 0.0,
        'median_total_tokens': float(sorted(token_vals)[len(token_vals) // 2]) if token_vals else 0.0,
        'median_elapsed_seconds': float(sorted(time_vals)[len(time_vals) // 2]) if time_vals else 0.0,
        'median_repair_cycles': float(sorted(repair_vals)[len(repair_vals) // 2]) if repair_vals else 0.0,
        'completion_rate': float(completed_count / n_total),
        'median_prompt_tokens': float(sorted(token_vals)[len(token_vals) // 2]) if token_vals else 0.0,
        'median_completion_tokens': float(sorted(token_vals)[len(token_vals) // 2]) if token_vals else 0.0,
    }


def load_benchmark_data() -> pd.DataFrame:
    """Load benchmark summaries, compute per-task metrics and return a tidy DataFrame."""
    rows: list[dict[str, object]] = []
    for dataset in DATASET_LEVELS:
        raw = _load_dataset(dataset)
        if not raw:
            continue
        metrics = _compute_metrics(raw)
        for metric_name, metric_value in metrics.items():
            rows.append({
                'method': dataset,
                'metric': metric_name,
                'value': metric_value,
            })
    if not rows:
        return pd.DataFrame(columns=['method', 'metric', 'value'])
    return pd.DataFrame(rows)
