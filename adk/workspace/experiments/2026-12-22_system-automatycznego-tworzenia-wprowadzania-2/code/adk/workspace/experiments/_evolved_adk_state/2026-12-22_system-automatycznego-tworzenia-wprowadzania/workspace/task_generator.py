"""Generates synthetic tasks of varying complexity to simulate the automated creation and modification of IT projects, returning structured task specifications consumable by pipeline and baseline modules."""
from dataclasses import dataclass, field
import random
TASK_CATEGORIES: list[str] = ['code_generation', 'documentation', 'testing', 'refactoring', 'illustration']
MAX_DESCRIPTION_LENGTH: int = 200
MAX_DEPENDENCY_FRACTION: float = 0.4

@dataclass
class TaskSpec:
    """Immutable specification of a single synthetic task within the simulated IT project pipeline."""
    task_id: str
    category: str
    description: str
    dependencies: list[str] = field(default_factory=list)
    expected_duration_s: float = 1.0
    failure_probability: float = 0.0

def generate_tasks(n: int, complexity: int, seed: int) -> list[TaskSpec]:
    """Generates exactly n synthetic TaskSpec instances whose difficulty is governed by complexity (an integer from COMPLEXITY_LEVELS in parameters.py). Higher complexity increases the number of required sub-steps, the probability that each task has at least one predecessor, and the failure injection rate. Each task is assigned a unique task_id (string, format 'task_<i>'), a category drawn from TASK_CATEGORIES, a human-readable description string (length <= MAX_DESCRIPTION_LENGTH), a list of predecessor task_ids (empty when complexity is the lowest level or no unprocessed predecessors remain), an expected_duration_s (float > 0, growing with complexity), and a failure_probability (float in [0, 1] that grows with complexity). The returned list always has length n. Two calls with the same seed and identical parameters produce identical lists. When n is 0 an empty list is returned. When complexity exceeds the maximum defined in COMPLEXITY_LEVELS it is clamped to the highest level. The internal random state is derived from seed so that repeated calls with the same parameters are fully reproducible."""
    raise NotImplementedError
