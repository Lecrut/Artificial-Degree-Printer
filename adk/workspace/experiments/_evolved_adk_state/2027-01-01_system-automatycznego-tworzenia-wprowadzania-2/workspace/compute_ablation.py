"""Loads per-task records from adk/workspace/ablation/benchmark_summary.json and computes ablation comparison metrics grouped by variant."""
import json
from typing import Optional
import parameters
ABLATION_SUMMARY_PATH: str = 'adk/workspace/ablation/benchmark_summary.json'
ABLATION_VARIANTS: list[str] = ['with_h', 'with_evo', 'without_hypergraph', 'baseline']
ABLATION_METRIC_NAMES: list[str] = ['total_tokens', 'agent_call_count', 'clock_minutes', 'median_tokens', 'median_clock_minutes']
SMOKE_MAX_TASKS: int = parameters.SMOKE_OVERRIDES.get('ABLATION_MAX_TASKS', 5)

def load_ablation_tasks(path: str=ABLATION_SUMMARY_PATH) -> list[dict]:
    """Loads per-task records from the ablation benchmark summary JSON file at *path* (default `adk/workspace/ablation/benchmark_summary.json`). The file is expected to contain a top-level JSON object with a key mapping to a list of task records, or a top-level list. Each task record is returned as a plain dict with at least the keys 'task_id' (str), 'variant' (str, one of 'with_h', 'with_evo', 'without_hypergraph', 'baseline'), 'total_tokens' (int), 'agent_call_count' (int), 'clock_minutes' (float). Missing numeric keys default to 0. If the file does not exist, returns an empty list. If the smoke override is active, returns at most `SMOKE_MAX_TASKS` records."""
    raise NotImplementedError

def compute_ablation_metrics(tasks: list[dict]) -> list[dict]:
    """Computes aggregated ablation metrics grouped by variant. Each input dict must have a 'variant' key (str). For each distinct variant found in *tasks*, returns one dict per metric name in ABLATION_METRIC_NAMES with keys: 'variant' (str), 'metric' (str, one of 'total_tokens', 'agent_call_count', 'clock_minutes', 'median_tokens', 'median_clock_minutes'), 'value' (float). 'total_tokens', 'agent_call_count' and 'clock_minutes' are sums across all tasks of that variant. 'median_tokens' and 'median_clock_minutes' are medians of the per-task 'total_tokens' and 'clock_minutes' fields respectively. Returns an empty list if *tasks* is empty. The output list is sorted by variant name (alphabetically) then by metric name."""
    raise NotImplementedError
