"""Implements the baseline sequential harness that processes tasks in linear order without dependency tracking, state management beyond a simple cursor, fixed retry limits, or adaptive error recovery, serving as the reference for comparison with the graph-based approach."""
from dataclasses import dataclass, field
from parameters import MAX_RETRIES_PER_TASK
from task_generator import TaskSpec
_SIMULATED_SUCCESS_PROBABILITY: float = 0.7

@dataclass
class LinearResult:
    """Dataclass holding the aggregated outcome of a single linear harness execution over a batch of tasks, used by the evaluator to compute metrics."""
    tasks_total: int
    tasks_completed: int
    tasks_failed: int
    total_retries: int
    total_verifications_passed: int
    total_verifications_attempted: int
    elapsed_seconds: float
    per_task_results: list[tuple[int, bool, int]] = field(default_factory=list)

class LinearHarness:
    """Sequential baseline harness that iterates tasks in their given order, applying each with a fixed number of retries and a simple pass/fail model, with no dependency graph, no adaptive error recovery, and no pattern-based evolution."""
    max_retries: int

    def __init__(self, max_retries: int=MAX_RETRIES_PER_TASK):
        """Initialises the harness with the given maximum number of retries per task. The max_retries value is stored as an attribute and used during run; it must be a non-negative integer."""
        raise NotImplementedError

    def run(self, tasks: list[TaskSpec], seed: int) -> LinearResult:
        """Processes every task in the given list sequentially (in list order), using the provided seed to deterministically decide each task's success or failure on each attempt. Returns a LinearResult whose fields record how many tasks completed, failed, how many retries were used in total, how many verification attempts passed, and the elapsed simulated time. Each per_task_results entry is a tuple of (task spec_id, completed boolean, retries_used integer) in the same order as the input tasks list. If tasks is empty, returns a LinearResult with all counts at zero. Two calls with identical tasks and seed produce identical LinearResult values."""
        raise NotImplementedError
