"""Computes evaluation metrics (test pass rate, code quality, text consistency, overall quality) from benchmark results dictionaries and loads pre-existing benchmark result data from the ADK workspace for the evaluation pipeline."""
from parameters import METRICS
from parameters import BENCHMARK_RESULTS_DIR
from pathlib import Path
import json

_DEFAULT_METRIC_VALUE: float = 0.0
_QUALITY_WEIGHT: float = 0.4
_CONSISTENCY_WEIGHT: float = 0.3


def load_task_results(task_id: str) -> list[dict]:
    """Reads pre-existing benchmark result data for the given task_id from BENCHMARK_RESULTS_DIR.

    Searches BENCHMARK_RESULTS_DIR / task_id/ recursively for JSON and JSONL files
    whose names contain the task_id. Returns the combined list of all result dicts
    found across all matching files, or an empty list if nothing is found.
    """
    task_dir = Path(BENCHMARK_RESULTS_DIR) / task_id
    if not task_dir.exists():
        return []

    results: list[dict] = []
    for file_path in sorted(task_dir.rglob('*')):
        if not file_path.is_file():
            continue
        if task_id not in file_path.name:
            continue
        suffix = file_path.suffix.lower()
        if suffix == '.json':
            try:
                raw = json.loads(file_path.read_text(encoding='utf-8'))
            except (json.JSONDecodeError, OSError):
                continue
            if isinstance(raw, list):
                results.extend(entry for entry in raw if isinstance(entry, dict))
            elif isinstance(raw, dict):
                results.append(raw)
        elif suffix == '.jsonl':
            try:
                lines = file_path.read_text(encoding='utf-8').splitlines()
            except OSError:
                continue
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(entry, dict):
                    results.append(entry)

    return results


def compute_test_pass_rate(results: dict) -> float:
    """Returns the fraction of tests that passed, as a float in [0.0, 1.0]."""
    tests_total = results.get('tests_total', 0)
    if not isinstance(tests_total, (int, float)) or tests_total <= 0:
        return 0.0
    tests_passed = results.get('tests_passed', 0)
    if not isinstance(tests_passed, (int, float)):
        return 0.0
    rate = tests_passed / tests_total
    return max(0.0, min(1.0, float(rate)))


def compute_code_quality_score(results: dict) -> float:
    """Returns a code quality score as a float in [0.0, 1.0]."""
    value = results.get('code_quality')
    if not isinstance(value, (int, float)):
        return _DEFAULT_METRIC_VALUE
    return max(0.0, min(1.0, float(value)))


def compute_text_consistency(results: dict) -> float:
    """Returns a text consistency score as a float in [0.0, 1.0]."""
    value = results.get('text_consistency')
    if not isinstance(value, (int, float)):
        return _DEFAULT_METRIC_VALUE
    return max(0.0, min(1.0, float(value)))


def compute_overall_quality(results: dict) -> float:
    """Returns a weighted overall quality score as a float in [0.0, 1.0]."""
    test_rate = compute_test_pass_rate(results)
    code_quality = compute_code_quality_score(results)
    text_consistency = compute_text_consistency(results)
    _test_weight: float = 1.0 - _QUALITY_WEIGHT - _CONSISTENCY_WEIGHT
    overall = _QUALITY_WEIGHT * code_quality + _CONSISTENCY_WEIGHT * text_consistency + _test_weight * test_rate
    return max(0.0, min(1.0, overall))


def evaluate_all(task_results: dict) -> dict:
    """Evaluates all metrics listed in parameters.METRICS for a single task's results dict."""
    _computation_map: dict[str, object] = {
        'test_pass_rate': compute_test_pass_rate,
        'code_quality': compute_code_quality_score,
        'text_consistency': compute_text_consistency,
        'overall_quality': compute_overall_quality,
    }
    return {
        name: _computation_map[name](task_results) if name in _computation_map else _DEFAULT_METRIC_VALUE
        for name in METRICS
    }
