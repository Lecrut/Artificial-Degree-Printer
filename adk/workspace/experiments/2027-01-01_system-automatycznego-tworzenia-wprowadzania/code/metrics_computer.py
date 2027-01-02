"""Computes the four declared research metrics (tokens_per_task, replan_cycles, test_pass_rate, completion_rate) from extracted task records, grouped by variant, returning tidy dictionaries ready for CSV assembly."""
import statistics
from typing import Any

def compute_tokens_per_task(tasks: list[dict]) -> float:
    """Computes the mean number of LLM tokens consumed per task. Sums the 'total_tokens' field (float) across all dicts in *tasks* and divides by len(tasks). Each dict in *tasks* is expected to be the output of data_loader.extract_task_record and must carry the key 'total_tokens'. Returns 0.0 if *tasks* is empty. The result is a non-negative float."""
    if not tasks:
        return 0.0
    total = sum((float(t['total_tokens']) for t in tasks))
    return total / len(tasks)

def compute_replan_cycles(tasks: list[dict]) -> float:
    """Computes the median number of replanning cycles across tasks. Collects the 'replan_cycles' field (int) from each dict in *tasks* and returns statistics.median of those values. Returns 0.0 if *tasks* is empty. The result is a non-negative float (median may be fractional for an even number of tasks)."""
    if not tasks:
        return 0.0
    cycles = [int(t['replan_cycles']) for t in tasks]
    return float(statistics.median(cycles))

def compute_test_pass_rate(tasks: list[dict]) -> float:
    """Computes the aggregate test pass rate across all tasks. Sums the 'tests_passed' field (int) and 'tests_total' field (int) across all dicts in *tasks*, then returns tests_passed_sum / tests_total_sum. Returns 0.0 if *tasks* is empty or if the sum of 'tests_total' is 0. The result is a float in [0.0, 1.0]."""
    if not tasks:
        return 0.0
    total_passed = sum((int(t['tests_passed']) for t in tasks))
    total_count = sum((int(t['tests_total']) for t in tasks))
    if total_count == 0:
        return 0.0
    return total_passed / total_count

def compute_completion_rate(tasks: list[dict]) -> float:
    """Computes the fraction of tasks that completed successfully. Counts how many dicts in *tasks* have 'completed' (bool) equal to True, then returns that count divided by len(tasks). Returns 0.0 if *tasks* is empty. The result is a float in [0.0, 1.0]."""
    if not tasks:
        return 0.0
    completed_count = sum((1 for t in tasks if t.get('completed') is True))
    return completed_count / len(tasks)

def compute_all_metrics(tasks: list[dict], variant: str) -> dict[str, float]:
    """Computes all four declared research metrics for a single variant and returns a dict with exactly the keys from parameters.EXTRACTABLE_METRICS: 'tokens_per_task', 'replan_cycles', 'test_pass_rate', 'completion_rate'. Each value is the float returned by the corresponding individual compute function applied to *tasks*. The *variant* argument (a str, one of parameters.VARIANTS_LEVELS) is included in the returned dict under the key 'variant' as a string value for identification purposes by the caller. The returned dict has five keys: 'variant' (str), 'tokens_per_task' (float), 'replan_cycles' (float), 'test_pass_rate' (float), 'completion_rate' (float). Returns a dict with all five keys even when *tasks* is empty (all metric values will be 0.0)."""
    return {'variant': variant, 'tokens_per_task': compute_tokens_per_task(tasks), 'replan_cycles': compute_replan_cycles(tasks), 'test_pass_rate': compute_test_pass_rate(tasks), 'completion_rate': compute_completion_rate(tasks)}
