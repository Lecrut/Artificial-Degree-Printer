"""Load existing benchmark result files (results.csv, events.jsonl, experiment_times.jsonl, academic_blueprint.json) from adk/workspace/benchmarks/ for each task in BENCHMARK_TASKS and return them as typed Python data structures for downstream analysis modules."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
from adk_params import BENCHMARK_TASKS
from adk.core.workspace_files import read_json_or, read_csv_rows, BLUEPRINT_FILE, RESULTS_FILE

BENCHMARKS_DIR: str = 'adk/workspace/benchmarks'
EVENTS_FILE: str = 'events.jsonl'
EXPERIMENT_TIMES_FILE: str = 'experiment_times.jsonl'
RESULTS_SUBDIR: str = 'results'
LOGS_SUBDIR: str = 'logs'


def load_all_results() -> list[tuple[str, list[dict[str, str]]]]:
    """Return (task_id, rows) pairs for every benchmark task in BENCHMARK_TASKS."""
    base = Path(BENCHMARKS_DIR)
    pairs: list[tuple[str, list[dict[str, str]]]] = []
    for task_id in BENCHMARK_TASKS:
        csv_path = base / task_id / RESULTS_SUBDIR / RESULTS_FILE
        _, rows = read_csv_rows(csv_path)
        pairs.append((task_id, rows))
    return pairs


def load_all_events() -> list[tuple[str, list[dict[str, Any]]]]:
    """Return (task_id, events) pairs from logs/events.jsonl for every benchmark task."""
    base = Path(BENCHMARKS_DIR)
    pairs: list[tuple[str, list[dict[str, Any]]]] = []
    for task_id in BENCHMARK_TASKS:
        events_path = base / task_id / LOGS_SUBDIR / EVENTS_FILE
        events: list[dict[str, Any]] = []
        if events_path.is_file():
            with events_path.open('r', encoding='utf-8') as fh:
                for line in fh:
                    stripped = line.strip()
                    if stripped:
                        events.append(json.loads(stripped))
        pairs.append((task_id, events))
    return pairs


def load_all_times() -> list[tuple[str, list[dict[str, Any]]]]:
    """Return (task_id, times) pairs from logs/experiment_times.jsonl for every benchmark task."""
    base = Path(BENCHMARKS_DIR)
    pairs: list[tuple[str, list[dict[str, Any]]]] = []
    for task_id in BENCHMARK_TASKS:
        times_path = base / task_id / LOGS_SUBDIR / EXPERIMENT_TIMES_FILE
        times: list[dict[str, Any]] = []
        if times_path.is_file():
            with times_path.open('r', encoding='utf-8') as fh:
                for line in fh:
                    stripped = line.strip()
                    if stripped:
                        times.append(json.loads(stripped))
        pairs.append((task_id, times))
    return pairs


def load_all_blueprints() -> list[tuple[str, dict[str, Any]]]:
    """Return (task_id, blueprint) pairs from academic_blueprint.json for every benchmark task."""
    base = Path(BENCHMARKS_DIR)
    pairs: list[tuple[str, dict[str, Any]]] = []
    for task_id in BENCHMARK_TASKS:
        blueprint_path = base / task_id / BLUEPRINT_FILE
        blueprint: dict[str, Any] = read_json_or(blueprint_path, {})
        pairs.append((task_id, blueprint))
    return pairs
