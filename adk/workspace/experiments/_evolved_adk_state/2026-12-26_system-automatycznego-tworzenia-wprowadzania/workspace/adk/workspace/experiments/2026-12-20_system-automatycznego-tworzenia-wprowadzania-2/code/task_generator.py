"""Generates deterministic benchmark task specifications with controllable size, complexity and seeded failure injection for reproducible harness evaluation."""
import random
from typing import Optional
from parameters import BASE_TOKEN_BUDGET, COMPLEXITY_FACTOR, COMPLEXITY_LEVELS, CONTEXT_THRESHOLD_FACTOR, CONTEXT_WINDOW_TOKENS, FAILURE_RATE_HIGH, FAILURE_RATE_LOW, FAILURE_RATE_MEDIUM, MAX_REPAIR_ATTEMPTS, MAX_TASK_COMPLEXITY, NUM_TASKS, SEEDS, TASK_SIZES_LEVELS, TASK_SIZE_FACTOR, TASK_SIZE_MULTIPLIER_LARGE, TASK_SIZE_MULTIPLIER_MEDIUM, TASK_SIZE_MULTIPLIER_SMALL, TOKEN_BUDGET_FACTOR, VERIFICATION_STEPS
_SIZE_MULTIPLIERS: dict[str, int] = {'small': TASK_SIZE_MULTIPLIER_SMALL, 'medium': TASK_SIZE_MULTIPLIER_MEDIUM, 'large': TASK_SIZE_MULTIPLIER_LARGE}
_complexity_multiplier_map: dict[str, int] = {}
for _i, _level in enumerate(COMPLEXITY_LEVELS):
    if COMPLEXITY_FACTOR == 'linear':
        _complexity_multiplier_map[_level] = _i + 1
    elif COMPLEXITY_FACTOR == 'exponential':
        _complexity_multiplier_map[_level] = 2 ** _i
    else:
        _complexity_multiplier_map[_level] = _i + 1
COMPLEXITY_TO_MULTIPLIER: dict[str, int] = {level: _complexity_multiplier_map[level] for level in COMPLEXITY_LEVELS}
TASK_SIZE_TO_MULTIPLIER: dict[str, int] = {level: _SIZE_MULTIPLIERS[level] for level in TASK_SIZES_LEVELS}
DEFAULT_NUM_TASKS: int = NUM_TASKS
DEFAULT_SEED: int = SEEDS[0]
DEFAULT_TASK_SIZE: str = 'medium'
DEFAULT_COMPLEXITY: str = 'medium'
DEFAULT_FAILURE_RATE: float = FAILURE_RATE_MEDIUM

def generate_tasks(num_tasks: int, task_size: str, seed: int) -> list[dict]:
    """Generate a deterministic list of benchmark task specifications.

    num_tasks determines the count of tasks (must be >= 1). task_size selects
    the size factor from TASK_SIZES_LEVELS ('small', 'medium', 'large') which
    scales the token budget. seed ensures reproducibility: two calls with
    identical arguments return the same list. Each complexity level from
    COMPLEXITY_LEVELS is distributed evenly across tasks via round-robin when
    num_tasks > len(COMPLEXITY_LEVELS). Each returned task dict has keys:
    'spec_id' (int, zero-indexed), 'complexity' (str, one of COMPLEXITY_LEVELS),
    'task_size' (str, equal to the input task_size),
    'token_budget' (int, computed as int(BASE_TOKEN_BUDGET * COMPLEXITY_TO_MULTIPLIER[complexity]
    * TASK_SIZE_TO_MULTIPLIER[task_size] * TOKEN_BUDGET_FACTOR)),
    'verification_steps' (int, VERIFICATION_STEPS), 'max_repair_attempts' (int),
    'context_threshold' (float). No failures are injected; use inject_failures
    for that. Returns an empty list only if num_tasks is 0."""
    if num_tasks == 0:
        return []
    rng = random.Random(seed)
    size_multiplier = TASK_SIZE_TO_MULTIPLIER[task_size]
    tasks: list[dict] = []
    for i in range(num_tasks):
        complexity = COMPLEXITY_LEVELS[i % len(COMPLEXITY_LEVELS)]
        multiplier = COMPLEXITY_TO_MULTIPLIER[complexity]
        token_budget = int(BASE_TOKEN_BUDGET * multiplier * size_multiplier * TOKEN_BUDGET_FACTOR)
        verification_steps = VERIFICATION_STEPS
        context_threshold = float(CONTEXT_WINDOW_TOKENS * CONTEXT_THRESHOLD_FACTOR)
        rng.random()
        tasks.append({'spec_id': i, 'complexity': complexity, 'task_size': task_size, 'token_budget': token_budget, 'verification_steps': verification_steps, 'max_repair_attempts': MAX_REPAIR_ATTEMPTS, 'context_threshold': context_threshold})
    return tasks

def generate_task(spec_id: int, complexity: str, seed: int, task_size: str=DEFAULT_TASK_SIZE) -> dict:
    """Generate a single benchmark task specification.

    spec_id is a unique integer identifier for the task. complexity selects
    the difficulty tier from COMPLEXITY_LEVELS ('low', 'medium', 'high').
    seed is an integer used for any randomized component within the task;
    two calls with identical arguments return an equal dict. task_size selects
    the size factor from TASK_SIZES_LEVELS ('small', 'medium', 'large');
    when omitted it defaults to DEFAULT_TASK_SIZE ('medium').
    The returned dict has keys: 'spec_id' (int, equal to the input spec_id),
    'complexity' (str, equal to the input complexity),
    'task_size' (str, equal to the input task_size),
    'token_budget' (int, computed as int(BASE_TOKEN_BUDGET
    * COMPLEXITY_TO_MULTIPLIER[complexity] * TASK_SIZE_TO_MULTIPLIER[task_size]
    * TOKEN_BUDGET_FACTOR)),
    'verification_steps' (int, VERIFICATION_STEPS), 'max_repair_attempts'
    (int, MAX_REPAIR_ATTEMPTS), 'context_threshold' (float, CONTEXT_WINDOW_TOKENS
    * CONTEXT_THRESHOLD_FACTOR). Raises KeyError if complexity is not in
    COMPLEXITY_LEVELS or task_size is not in TASK_SIZES_LEVELS."""
    if complexity not in COMPLEXITY_LEVELS:
        raise KeyError(f'Unknown complexity: {complexity!r}. Must be one of {COMPLEXITY_LEVELS}.')
    if task_size not in TASK_SIZES_LEVELS:
        raise KeyError(f'Unknown task_size: {task_size!r}. Must be one of {TASK_SIZES_LEVELS}.')
    rng = random.Random(seed)
    multiplier = COMPLEXITY_TO_MULTIPLIER[complexity]
    size_multiplier = TASK_SIZE_TO_MULTIPLIER[task_size]
    token_budget = int(BASE_TOKEN_BUDGET * multiplier * size_multiplier * TOKEN_BUDGET_FACTOR)
    verification_steps = VERIFICATION_STEPS
    context_threshold = float(CONTEXT_WINDOW_TOKENS * CONTEXT_THRESHOLD_FACTOR)
    rng.random()
    return {'spec_id': spec_id, 'complexity': complexity, 'task_size': task_size, 'token_budget': token_budget, 'verification_steps': verification_steps, 'max_repair_attempts': MAX_REPAIR_ATTEMPTS, 'context_threshold': context_threshold}

def inject_failures(tasks: list[dict], failure_rate: float, seed: int) -> list[dict]:
    """Inject synthetic failure flags into a list of task specifications for simulating error-recovery scenarios.

    tasks is the list of dicts produced by generate_tasks or generate_task.
    failure_rate is a float in [0, 1] representing the fraction of tasks that
    should carry a failure flag; 0.0 means no failures, 1.0 means all tasks
    carry failures. seed ensures determinism: two calls with identical arguments
    mutate the same tasks. Returns the same list object (mutated in place) with
    an additional key 'failures' on each task dict. The 'failures' value is a
    list of dicts, each having keys 'kind' (str, one of 'test_failure',
    'build_error', 'type_error') and 'attempt' (int, the attempt number at which
    the failure occurs, in range [1, max_repair_attempts]). Each task has at
    most one failure entry. An empty input list returns an empty list. A
    failure_rate of 0.0 adds an empty 'failures' list to every task."""
    failure_kinds = ['test_failure', 'build_error', 'type_error']
    rng = random.Random(seed)
    num_failures = int(len(tasks) * failure_rate)
    failure_indices = set(rng.sample(range(len(tasks)), min(num_failures, len(tasks))))
    for i, task in enumerate(tasks):
        if i in failure_indices:
            kind = failure_kinds[rng.randrange(len(failure_kinds))]
            attempt = rng.randint(1, task['max_repair_attempts'])
            task['failures'] = [{'kind': kind, 'attempt': attempt}]
        else:
            task['failures'] = []
    return tasks
