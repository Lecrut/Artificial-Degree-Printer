"""Loads the author's existing benchmark result JSON files (ablation and full benchmarks), extracts per-task measurement records, and assigns the experimental variant by source file, using explicit constants for all JSON schema keys."""
import json
from pathlib import Path

ABLATION_RESULTS_PATH: str = 'adk/workspace/ablation/benchmark_summary.json'
BENCHMARK_RESULTS_PATH: str = 'adk/workspace/benchmarks/benchmark_summary.json'
TASKS_KEY: str = 'tasks'
TASK_ID_KEY: str = 'task_id'
DOMAIN_KEY: str = 'domain'
TOTAL_TOKENS_KEY: str = 'total_tokens'
REPLAN_CYCLES_KEY: str = 'replan_cycles'
TESTS_PASSED_KEY: str = 'tests_passed'
TESTS_TOTAL_KEY: str = 'tests_total'
COMPLETED_KEY: str = 'completed'
VARIANT_FIELD_KEY: str = 'variant'
VARIANT_FULL_HARNESS: str = 'full_harness'
VARIANT_WITHOUT_HYPERGRAPH: str = 'without_hypergraph'
ALT_FIELDS: dict[str, list[str]] = {'total_tokens': ['tokens_used'], 'replan_cycles': ['replans'], 'tests_passed': ['passed_tests'], 'tests_total': ['total_tests']}
STATUS_COMPLETED: str = 'COMPLETED'


def load_ablation_results(path: str) -> list[dict]:
    """Reads the ablation benchmark summary JSON file at *path* and returns the tasks list."""
    file_path = Path(path)
    with file_path.open(encoding='utf-8') as fh:
        data: dict = json.load(fh)
    tasks: list[dict] = data[TASKS_KEY]
    return tasks


def load_benchmark_results(path: str) -> list[dict]:
    """Reads the full benchmark summary JSON file at *path* and returns the tasks list."""
    file_path = Path(path)
    with file_path.open(encoding='utf-8') as fh:
        data: dict = json.load(fh)
    tasks: list[dict] = data[TASKS_KEY]
    return tasks


def _lookup(task_entry: dict, primary_key: str, alt_group: str) -> object:
    """Tries primary key, then each alternative key, recursing into nested dicts; returns first non-None value or None."""
    if primary_key in task_entry and task_entry[primary_key] is not None:
        return task_entry[primary_key]
    for alt_key in ALT_FIELDS.get(alt_group, []):
        if alt_key in task_entry and task_entry[alt_key] is not None:
            return task_entry[alt_key]
    for value in task_entry.values():
        if isinstance(value, dict):
            result = _lookup(value, primary_key, alt_group)
            if result is not None:
                return result
    return None


def extract_task_record(task_entry: dict) -> dict:
    """Extracts a normalized measurement record from a raw task-entry dict, without variant assignment."""
    task_id: str = task_entry[TASK_ID_KEY]
    domain: str = task_entry[DOMAIN_KEY]
    raw_tokens = _lookup(task_entry, TOTAL_TOKENS_KEY, 'total_tokens')
    total_tokens: float = float(raw_tokens) if raw_tokens is not None else 0.0
    raw_replans = _lookup(task_entry, REPLAN_CYCLES_KEY, 'replan_cycles')
    replan_cycles: int = int(raw_replans) if raw_replans is not None else 0
    raw_passed = _lookup(task_entry, TESTS_PASSED_KEY, 'tests_passed')
    tests_passed: int = int(raw_passed) if raw_passed is not None else 0
    raw_total = _lookup(task_entry, TESTS_TOTAL_KEY, 'tests_total')
    tests_total: int = int(raw_total) if raw_total is not None else 0
    completed = False
    for d in [task_entry] + [v for v in task_entry.values() if isinstance(v, dict)]:
        if COMPLETED_KEY in d:
            val = d[COMPLETED_KEY]
            if isinstance(val, str):
                completed = val.upper() == STATUS_COMPLETED or val.upper() == 'TRUE'
            elif isinstance(val, bool):
                completed = val
            else:
                completed = bool(val)
            break
    return {
        'task_id': task_id,
        'domain': domain,
        'total_tokens': total_tokens,
        'replan_cycles': replan_cycles,
        'tests_passed': tests_passed,
        'tests_total': tests_total,
        'completed': completed,
    }


def assign_variant(records: list[dict], variant: str) -> list[dict]:
    """Returns a new list where every record has a 'variant' key set to the given variant string."""
    return [{**record, 'variant': variant} for record in records]
