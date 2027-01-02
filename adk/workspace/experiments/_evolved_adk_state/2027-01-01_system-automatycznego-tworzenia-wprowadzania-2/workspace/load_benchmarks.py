"""Loads per-task records from adk/workspace/benchmarks/benchmark_summary.json and adk/workspace/ablation/benchmark_summary.json and returns them as a unified list of dicts with normalised keys."""
import json
from typing import Any
from parameters import DATASET_LEVELS
from parameters import SMOKE_OVERRIDES
_BENCHMARKS_PATH: str = 'adk/workspace/benchmarks/benchmark_summary.json'
_ABLATION_PATH: str = 'adk/workspace/ablation/benchmark_summary.json'
_SMOKE_BENCHMARKS_PATH: str = 'adk/workspace/benchmarks/benchmark_summary.json'
_SMOKE_ABLATION_PATH: str = 'adk/workspace/ablation/benchmark_summary.json'
_MAX_TASKS: int = SMOKE_OVERRIDES.get('max_tasks', 1000)
_KEY_TASK_ID: str = 'task_id'
_KEY_STATUS: str = 'status'
_KEY_DOMAIN: str = 'domain'
_KEY_TITLE_EN: str = 'title_en'
_KEY_REPLAN_COUNT: str = 'replan_count'
_KEY_ARCHITECTURE_CYCLES: str = 'architecture_cycles'
_KEY_TOKEN_USAGE: str = 'token_usage'
_KEY_TOTAL_TOKENS: str = 'total_tokens'
_KEY_PROMPT_TOKENS: str = 'total_prompt_tokens'
_KEY_COMPLETION_TOKENS: str = 'total_completion_tokens'
_KEY_ELAPSED_MS: str = 'total_elapsed_ms'
_KEY_ELAPSED_SECONDS: str = 'total_elapsed_seconds'


def _safe_int(value: Any) -> int:
    """Coerces *value* to int, summing list elements or returning 0 for non-numeric types."""
    if isinstance(value, list):
        return sum(_safe_int(v) for v in value)
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return 0


def _safe_float(value: Any) -> float:
    """Coerces *value* to float, summing list elements or returning 0.0 for non-numeric types."""
    if isinstance(value, list):
        return sum(_safe_float(v) for v in value)
    try:
        return float(value or 0.0)
    except (TypeError, ValueError):
        return 0.0


def _load_one_file(path: str, dataset: str) -> list[dict[str, Any]]:
    """Reads the JSON file at *path* and returns a list of normalised task dicts.

    Extracts the top-level 'tasks' list from the JSON content. Each task dict
    is mapped to a normalised dict with fixed keys and sensible defaults for
    missing numeric fields. Returns an empty list if the file is missing,
    malformed, or lacks a 'tasks' list.
    """
    import os
    if not os.path.isfile(path):
        return []
    try:
        with open(path, encoding='utf-8') as fh:
            data: dict[str, Any] = json.load(fh)
    except (json.JSONDecodeError, OSError, UnicodeDecodeError):
        return []
    tasks = data.get('tasks')
    if not isinstance(tasks, list):
        return []
    results: list[dict[str, Any]] = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        token_usage: dict[str, Any] = task.get('token_usage', {})
        if not isinstance(token_usage, dict):
            token_usage = {}
        elapsed_ms = _safe_float(task.get(_KEY_ELAPSED_MS, 0.0))
        elapsed_seconds = task.get(_KEY_ELAPSED_SECONDS)
        if elapsed_seconds is None:
            elapsed_seconds = elapsed_ms / 1000.0
        else:
            elapsed_seconds = _safe_float(elapsed_seconds)
        record: dict[str, Any] = {
            'task_id': str(task.get(_KEY_TASK_ID, '')),
            'dataset': dataset,
            'status': str(task.get(_KEY_STATUS, '')),
            'domain': str(task.get(_KEY_DOMAIN, '')),
            'title_en': str(task.get(_KEY_TITLE_EN, '')),
            'replan_count': _safe_int(task.get(_KEY_REPLAN_COUNT, 0)),
            'architecture_cycles': _safe_int(task.get(_KEY_ARCHITECTURE_CYCLES, 0)),
            'total_tokens': _safe_int(token_usage.get(_KEY_TOTAL_TOKENS, task.get(_KEY_TOTAL_TOKENS, 0))),
            'total_prompt_tokens': _safe_int(token_usage.get(_KEY_PROMPT_TOKENS, task.get(_KEY_PROMPT_TOKENS, 0))),
            'total_completion_tokens': _safe_int(token_usage.get(_KEY_COMPLETION_TOKENS, task.get(_KEY_COMPLETION_TOKENS, 0))),
            'elapsed_ms': elapsed_ms,
            'elapsed_seconds': float(elapsed_seconds),
        }
        results.append(record)
    return results


def load_tasks() -> list[dict[str, Any]]:
    """Loads per-task records from both benchmark summary files and returns a unified list."""
    all_tasks: list[dict[str, Any]] = []
    all_tasks.extend(_load_one_file(_BENCHMARKS_PATH, 'benchmarks'))
    all_tasks.extend(_load_one_file(_ABLATION_PATH, 'ablation'))
    if _MAX_TASKS < len(all_tasks):
        all_tasks = all_tasks[:_MAX_TASKS]
    return all_tasks
