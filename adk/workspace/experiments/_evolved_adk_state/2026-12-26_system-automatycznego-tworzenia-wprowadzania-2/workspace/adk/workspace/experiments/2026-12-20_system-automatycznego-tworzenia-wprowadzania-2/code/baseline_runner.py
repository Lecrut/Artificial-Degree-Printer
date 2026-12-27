"""Simulates a baseline harness that processes tasks sequentially without state management, dynamic task routing, or adaptive error recovery."""
import random
import parameters
BASELINE_FAILURE_KINDS: list[str] = ['test_failure', 'build_error', 'type_error']
BASELINE_BASE_SUCCESS_RATE: float = 0.9
BASELINE_COMPLEXITY_PENALTY: float = 0.15
BASELINE_QUALITY_BASE: float = 0.85
BASELINE_COMPLEXITY_MULTIPLIER: dict[str, int] = {'low': 1, 'medium': 2, 'high': 3}

def run_baseline(tasks: list[dict], seed: int) -> dict:
    """Process all tasks sequentially in input order using the baseline strategy (no state, no routing, no recovery).

    Returns a dict with keys: 'success_rate' (float in [0, 1], fraction of tasks that completed successfully),
    'quality_score' (float in [0, 1], average quality across all tasks), 'recovery_rate' (float in [0, 1], always
    0.0 since the baseline has no recovery), 'results' (list of dicts, one per task produced by
    process_task_linear, in input order). Two calls with the same tasks list and same seed produce the same result
    dict; different seeds may produce different outcomes because the seed is combined with each task's spec_id
    to derive the per-task RNG. An empty tasks list returns success_rate=0.0, quality_score=0.0, recovery_rate=0.0,
    results=[].
    """
    if not tasks:
        return {'success_rate': 0.0, 'quality_score': 0.0, 'recovery_rate': 0.0, 'results': []}
    results: list[dict] = [process_task_linear(task, seed) for task in tasks]
    success_count = sum((1 for r in results if r['success']))
    success_rate = success_count / len(tasks)
    quality_score = sum((r['quality'] for r in results)) / len(tasks)
    return {'success_rate': success_rate, 'quality_score': quality_score, 'recovery_rate': 0.0, 'results': results}

def process_task_linear(task: dict, seed: int=0) -> dict:
    """Process a single task sequentially with no state management or recovery.

    The task dict must have keys 'spec_id' (int), 'complexity' (str), 'token_budget' (int),
    'max_repair_attempts' (int). The optional 'seed' parameter (default 0) is combined with
    'spec_id' to derive a per-task RNG so that different seeds can produce different outcomes.
    Success probability decreases with complexity. Returns a dict with keys: 'spec_id', 'success',
    'quality', 'attempts' (always 1), 'recovered' (always False).
    """
    base_success_rate: float = getattr(parameters, 'BASELINE_BASE_SUCCESS_RATE', BASELINE_BASE_SUCCESS_RATE)
    complexity_penalty: float = getattr(parameters, 'BASELINE_COMPLEXITY_PENALTY', BASELINE_COMPLEXITY_PENALTY)
    quality_base: float = getattr(parameters, 'BASELINE_QUALITY_BASE', BASELINE_QUALITY_BASE)
    complexity = task['complexity']
    multiplier = BASELINE_COMPLEXITY_MULTIPLIER[complexity]
    success_prob = base_success_rate - multiplier * complexity_penalty
    success_prob = max(0.0, min(1.0, success_prob))
    quality = quality_base - multiplier * complexity_penalty
    quality = max(0.0, min(1.0, quality))
    combined_seed: int = seed * 1000003 + task['spec_id']
    rng = random.Random(combined_seed)
    success = rng.random() < success_prob
    return {'spec_id': task['spec_id'], 'success': success, 'quality': quality, 'attempts': 1, 'recovered': False}
