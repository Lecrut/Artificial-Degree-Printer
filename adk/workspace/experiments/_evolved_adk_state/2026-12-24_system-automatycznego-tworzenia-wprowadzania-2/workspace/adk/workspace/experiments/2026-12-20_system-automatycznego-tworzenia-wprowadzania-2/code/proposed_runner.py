"""Simulates the proposed harness that manages task state on a hypergraph, performs dynamic routing, adaptive error recovery and verification-gated execution."""
import random
from parameters import CONTEXT_THRESHOLD_FACTOR, CONTEXT_WINDOW_TOKENS, MAX_REPAIR_ATTEMPTS, MAX_TASK_COMPLEXITY, VERIFICATION_STEPS

PROPOSED_SUCCESS_BASE: float = 0.95
PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT: float = 0.05
BASELINE_SUCCESS_RATE_LOW: float = 0.55
BASELINE_SUCCESS_RATE_MEDIUM: float = 0.4
BASELINE_SUCCESS_RATE_HIGH: float = 0.25
PROPOSED_BASELINE_SUCCESS_FLOOR: float = 0.7
RECOVERY_SUCCESS_PROBABILITY: float = 0.8
ROUTING_COMPLEXITY_THRESHOLD: int = 5
COMPLEXITY_SCORES: dict[str, int] = {'low': 1, 'medium': 3, 'high': 7}


def run_proposed(tasks: list[dict], seed: int) -> dict:
    """Simulate the proposed harness processing a list of task specifications sequentially with full state management, dynamic routing, verification gates and adaptive error recovery.

    Each task dict must contain at least the keys produced by generate_tasks: 'spec_id', 'complexity', 'token_budget', 'verification_steps', 'max_repair_attempts', 'context_threshold', and optionally 'failures'. An internal state is maintained across all tasks, tracking cumulative context usage, total verifications performed and the count of recovery actions. For each task: route the task via route_task to determine the execution path, then simulate execution with verification-gated checks. If the task has injected failures in its 'failures' key, invoke recover_from_failure for each failure entry. Two calls with the same tasks list and identical seed produce identical results. Returns a dict with keys: 'success_rate' (float in [0,1], fraction of tasks that completed successfully after all repairs), 'quality_score' (float in [0,1], average quality across all tasks based on verification steps completed and complexity handled), 'recovery_rate' (float in [0,1], fraction of injected failures that were successfully recovered), 'tasks_processed' (int, number of tasks in the input list), 'total_verifications' (int, total verification steps executed across all tasks), 'recovery_attempts' (int, total number of recovery attempts made), 'context_used' (int, total simulated context tokens consumed). Returns zeroed metrics dict when tasks is empty.
    """
    if not tasks:
        return {'success_rate': 0.0, 'quality_score': 0.0, 'recovery_rate': 0.0, 'tasks_processed': 0, 'total_verifications': 0, 'recovery_attempts': 0, 'context_used': 0}
    rng = random.Random(seed)
    state: dict = {'context_used': 0}
    total_verifications = 0
    recovery_attempts = 0
    total_failures = 0
    successful_recoveries = 0
    completed_successfully = 0
    quality_sum = 0.0
    for task in tasks:
        route = route_task(task, state)
        estimated_tokens = route['estimated_tokens']
        state['context_used'] += estimated_tokens
        verifications = route['priority'] * VERIFICATION_STEPS
        total_verifications += verifications
        failures: list = task.get('failures', [])
        total_failures += len(failures)
        all_recovered = True
        for failure_idx, failure in enumerate(failures):
            recovery = recover_from_failure(task, failure_idx + 1)
            recovery_attempts += 1
            state['context_used'] += recovery['additional_tokens']
            if not recovery['recovered']:
                all_recovered = False
            else:
                successful_recoveries += 1
        base_success = max(PROPOSED_SUCCESS_BASE - len(failures) * PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT, PROPOSED_BASELINE_SUCCESS_FLOOR)
        task_succeeded = rng.random() < base_success
        if task_succeeded and all_recovered:
            completed_successfully += 1
            quality_sum += min(1.0, verifications / (MAX_TASK_COMPLEXITY * VERIFICATION_STEPS))
    n = len(tasks)
    return {'success_rate': completed_successfully / n, 'quality_score': quality_sum / n, 'recovery_rate': successful_recoveries / total_failures if total_failures > 0 else 1.0, 'tasks_processed': n, 'total_verifications': total_verifications, 'recovery_attempts': recovery_attempts, 'context_used': state['context_used']}


def route_task(task: dict, state: dict) -> dict:
    """Determine the execution route for a single task based on its complexity and the current harness state.

    The task dict must contain 'complexity' (str from 'low', 'medium', 'high'), 'token_budget' (int), and 'context_threshold' (float). The state dict is the mutable harness state maintained by run_proposed and must contain key 'context_used' (int, tokens consumed so far). Returns a dict with keys: 'route' (str, one of 'direct', 'deferred', 'escalated' — 'direct' for low complexity tasks with sufficient context budget, 'deferred' when context_used exceeds context_threshold, 'escalated' for high complexity tasks), 'priority' (int, processing priority where lower is higher priority, computed from COMPLEXITY_SCORES), 'estimated_tokens' (int, estimated context tokens this task will consume, derived from task token_budget). Does not mutate task or state.
    """
    complexity = task['complexity']
    token_budget = task['token_budget']
    context_threshold = task['context_threshold']
    context_used = state['context_used']
    priority = COMPLEXITY_SCORES.get(complexity, MAX_TASK_COMPLEXITY)
    estimated_tokens = token_budget
    complexity_score = COMPLEXITY_SCORES.get(complexity, 0)
    threshold_budget = context_threshold * CONTEXT_WINDOW_TOKENS
    if complexity_score > ROUTING_COMPLEXITY_THRESHOLD:
        route = 'escalated'
    elif context_used + estimated_tokens > threshold_budget:
        route = 'deferred'
    else:
        route = 'direct'
    return {'route': route, 'priority': priority, 'estimated_tokens': estimated_tokens}


def recover_from_failure(task: dict, attempt: int) -> dict:
    """Attempt adaptive error recovery for a task that encountered a failure.

    The task dict must contain 'max_repair_attempts' (int), 'complexity' (str), and 'spec_id' (int). attempt is the 1-based attempt number at which the failure occurred (from the task's 'failures' list). Recovery strategy varies by attempt number: attempt 1 triggers a simple retry with the same parameters, attempt 2 triggers a context-aware replanning step reflected in higher additional_tokens, attempt 3 and beyond trigger an escalated repair with reduced success probability due to accumulated attempts. Returns a dict with keys: 'recovered' (bool, whether recovery succeeded — uses a deterministic simulation based on the attempt number and task complexity rather than a random draw, so the same inputs always produce the same result), 'strategy' (str, one of 'retry', 'replan', 'escalated_repair'), 'additional_tokens' (int, extra context tokens consumed by the recovery attempt, scaled by attempt number and complexity).
    """
    complexity = task['complexity']
    max_attempts = task.get('max_repair_attempts', MAX_REPAIR_ATTEMPTS)
    complexity_score = COMPLEXITY_SCORES.get(complexity, 1)
    if attempt <= 1:
        strategy = 'retry'
    elif attempt <= 2:
        strategy = 'replan'
    else:
        strategy = 'escalated_repair'
    if attempt > max_attempts:
        recovered = False
    else:
        success_threshold = RECOVERY_SUCCESS_PROBABILITY - (attempt - 1) * PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT - complexity_score * PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT
        success_threshold = max(success_threshold, PROPOSED_BASELINE_SUCCESS_FLOOR - RECOVERY_SUCCESS_PROBABILITY)
        spec_id = task.get('spec_id', 0)
        deterministic_value = (spec_id * 7 + attempt * 13 + complexity_score * 3) % 100 / 100.0
        recovered = deterministic_value < success_threshold
    base_tokens = task.get('token_budget', 0)
    additional_tokens = int(base_tokens * (PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT + attempt * PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT) * (1 + complexity_score * PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT))
    return {'recovered': recovered, 'strategy': strategy, 'additional_tokens': additional_tokens}
