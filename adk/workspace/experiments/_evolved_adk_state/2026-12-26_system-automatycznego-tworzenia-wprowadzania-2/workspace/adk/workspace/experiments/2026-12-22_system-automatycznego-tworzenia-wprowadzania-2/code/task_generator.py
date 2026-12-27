"""Generates deterministic synthetic task specifications of varying complexity to simulate automated IT project creation and modification tasks, with controllable module count, test requirement, documentation depth, revision complexity, and seeded failure injection for reproducible harness evaluation."""
from parameters import COMPLEXITY_LEVELS
from parameters import TASK_COUNT
from parameters import TASK_GENERATION_SEED
from parameters import MAX_RETRIES_PER_TASK
from dataclasses import dataclass, field
MODULE_COUNT_RANGES: tuple[int, int] = (2, 12)
TEST_COUNT_RANGES: tuple[int, int] = (1, 8)
DOC_DEPTH_RANGES: tuple[int, int] = (1, 5)
REVISION_STEP_RANGES: tuple[int, int] = (0, 4)
DEFAULT_FAILURE_RATE: float = 0.2

@dataclass
class TaskSpec:
    """Immutable dataclass representing a synthetic IT project creation or modification task specification with deterministic properties for harness evaluation."""
    spec_id: int
    complexity: float
    module_count: int
    test_count: int
    doc_depth: int
    revision_steps: int
    expected_failures: list[int] = field(default_factory=list)
    task_size: int = 1

def generate_tasks(n: int, complexity: float, seed: int) -> list[TaskSpec]:
    """Generates a list of n deterministic task specifications at the given complexity level (a float in [0.0, 1.0]) using the provided seed for reproducibility. Returns exactly n TaskSpec objects with unique sequential spec_id values starting from 1. Two calls with identical arguments return identical lists. If complexity is 0.0, all tasks have minimal module count, test count, doc depth, and revision steps; if 1.0, all are maximal. Values between scale each dimension linearly between its min and max range. An empty list is returned when n is 0."""
    raise NotImplementedError

def generate_task(spec_id: int, complexity: float, seed: int, task_size: int) -> TaskSpec:
    """Generates a single TaskSpec with the given spec_id, complexity level (float in [0.0, 1.0]), deterministic seed, and task_size controlling the scale multiplier (task_size must be a positive integer). Returns a TaskSpec with module_count, test_count, doc_depth, and revision_steps scaled proportionally to complexity and task_size, each at least 1 (except revision_steps which may be 0). Two calls with the same arguments return identical results."""
    raise NotImplementedError

def inject_failures(tasks: list[TaskSpec], failure_rate: float, seed: int) -> list[TaskSpec]:
    """Takes a list of TaskSpec objects and deterministically selects a subset for failure injection based on failure_rate (a float in [0.0, 1.0] indicating the proportion of tasks to mark as failure-prone) and the provided seed. Returns a new list of TaskSpec objects where selected tasks have expected_failures set to a positive integer (1 to MAX_RETRIES_PER_TASK), simulating tasks that will require retries or encounter errors during harness execution. Non-selected tasks have expected_failures set to an empty list. The original input list is not modified. Two calls with the same arguments return identical results. If failure_rate is 0.0, no failures are injected; if 1.0, all tasks are marked."""
    raise NotImplementedError
