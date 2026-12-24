"""Aggregates per-task results from both baseline and ADK methods across all benchmark tasks and seeds into tidy results.csv rows with method, metric, value, std_dev, n_runs, and setting columns."""
import csv
import math
import statistics
from typing import Any
from parameters import COMPLEXITY_LEVELS
RESULT_COLUMNS: list[str] = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
METRIC_NAMES: list[str] = ['task_success_rate', 'mean_repair_cycles', 'throughput_tasks_per_minute']

def aggregate_all_results(baseline_results: dict[int, dict[str, Any]], adk_results: dict[int, dict[str, Any]]) -> list[dict[str, str]]:
    """Aggregates per-seed pipeline results from both methods into a flat list of tidy result-row dicts. Each argument is a dict mapping seed index (int, 0-based positional in the seeds list) to the top-level return value of run_linear_pipeline or run_adk_pipeline respectively (each containing key 'task_results' as a list of per-task dicts with keys 'task_id', 'success', 'repair_cycles', 'elapsed_s' or 'elapsed_seconds', and 'complexity_level' for baseline). For every (method, metric_name, seed_index) triple the function extracts individual per-task values, groups them by complexity_level (read from 'complexity_level' key if present, otherwise inferred from task position), computes the mean and standard deviation (sample stdev, ddof=1; 0.0 if only one observation), and emits one row per complexity level plus one aggregate row with an empty setting string. Each returned row is a dict with keys: 'method' (str, either 'adk_harness' or 'linear_pipeline'), 'metric' (str, one of METRIC_NAMES: 'task_success_rate', 'mean_repair_cycles', 'throughput_tasks_per_minute'), 'value' (str, the mean formatted as a decimal string), 'std_dev' (str, sample standard deviation formatted as decimal string, '0.0' if n_runs is 1 or 0), 'n_runs' (str, count of observations contributing to that row as an integer string), 'setting' (str, 'complexity_level=<int>' for per-level rows, empty string for the aggregate). The function does not modify its inputs. If both dicts are empty the function returns an empty list."""
    raise NotImplementedError

def compute_summary_statistics(results_list: list[dict[str, str]]) -> dict[str, Any]:
    """Computes high-level summary statistics from a list of result-row dicts as produced by aggregate_all_results. Returns a dict with the following keys: 'n_methods' (int, number of distinct method values), 'n_metrics' (int, number of distinct metric values), 'n_settings' (int, number of distinct non-empty setting values), 'n_total_rows' (int, total number of rows in the input list), 'best_method_by_metric' (dict mapping each metric name found in results_list to the method string that achieves the highest mean 'value' on aggregate rows, i.e. rows where setting is empty; ties are broken lexicographically by method name). If results_list is empty the returned dict contains all counts as 0 and best_method_by_metric as an empty dict. The function does not modify its input."""
    raise NotImplementedError

def write_results_csv(rows: list[dict[str, str]], output_path: str) -> None:
    """Writes the given result rows to a CSV file at output_path. The file has a header row with columns 'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting' (in that order, matching RESULT_COLUMNS). Each subsequent line corresponds to one dict in rows, with values written as strings. The output directory is created if it does not exist (using os.makedirs with exist_ok). Rows whose keys do not match RESULT_COLUMNS are still written, using the keys present in each dict. If rows is empty the file is created with only the header line. Existing file at output_path is overwritten."""
    raise NotImplementedError
