"""Loads benchmark task specifications and results from the ADK workspace, discovering available benchmark tasks and their academic blueprints, literature, and execution logs."""
import json
import os
from typing import Any
from parameters import BENCHMARK_BASE_PATH

class BenchmarkSpec:
    """Represents a single benchmark task, holding its identifier and filesystem paths to its academic blueprint and execution results directory."""
    task_id: str
    blueprint_path: str
    results_dir: str
    category: str = ''
    title: str = ''

    def __init__(self, task_id: str, blueprint_path: str, results_dir: str):
        """Initializes a BenchmarkSpec with the given task identifier, path to the academic_blueprint.json file, and path to the directory containing execution results. The task_id is typically the directory name (e.g. '01_rl_tictactoe')."""
        raise NotImplementedError

    def load(self) -> dict[str, Any]:
        """Reads and returns the academic blueprint as a dictionary parsed from the JSON file at blueprint_path. The returned dict contains keys such as 'thesis_title', 'thesis_statement', 'parameters', 'metrics', 'hypothesis', 'planned_chapters', 'entrypoint', 'plots', and 'interfaces'. After loading, the category and title attributes are populated from the blueprint data (category is inferred from the task_id prefix mapping, title from 'thesis_title'). If the file does not exist or cannot be parsed, returns an empty dictionary. Calling load multiple times re-reads the file and returns the same content (the method is not cached)."""
        raise NotImplementedError

def discover_benchmarks(base_path: str) -> list[BenchmarkSpec]:
    """Scans the directory at base_path for subdirectories whose names start with a two-digit numeric prefix followed by an underscore (e.g. '01_rl_tictactoe'). For each qualifying directory that contains an academic_blueprint.json file, constructs a BenchmarkSpec and appends it to the result list. The list is sorted alphabetically by task_id. If the base_path does not exist or contains no valid benchmark directories, returns an empty list."""
    raise NotImplementedError

def load_benchmark_results(task_id: str) -> dict[str, Any]:
    """Loads the benchmark_summary.json file from the experiments directory under the task_id subdirectory, returning its contents as a dictionary. The returned dict mirrors the top-level keys of the summary file (e.g. 'status', 'total_llm_calls', 'total_elapsed_ms', 'tasks'). If the summary file does not exist or cannot be parsed, returns an empty dictionary."""
    raise NotImplementedError
