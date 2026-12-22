"""Generates synthetic tasks of varying complexity to simulate the automated creation and modification of IT projects, returning structured task specifications consumable by pipeline and baseline modules."""
from dataclasses import dataclass, field
import random

from parameters import COMPLEXITY_LEVELS

TASK_CATEGORIES: list[str] = ['code_generation', 'documentation', 'testing', 'refactoring', 'illustration']
MAX_DESCRIPTION_LENGTH: int = 200
MAX_DEPENDENCY_FRACTION: float = 0.4

_COMPLEXITY_MAX: int = max(COMPLEXITY_LEVELS)
_COMPLEXITY_MIN: int = min(COMPLEXITY_LEVELS)
_COMPLEXITY_RANGE: int = _COMPLEXITY_MAX - _COMPLEXITY_MIN

_DESCRIPTION_TEMPLATES: dict[str, list[str]] = {
    'code_generation': [
        'Implement the {name} module with full type annotations',
        'Create {name} class with initialization and serialization logic',
        'Write {name} utility functions following project conventions',
        'Generate {name} integration layer connecting core and adapters',
        'Build {name} factory producing configured instances',
    ],
    'documentation': [
        'Write API reference documentation for {name}',
        'Create architecture overview describing {name} component',
        'Document {name} usage patterns with illustrative examples',
        'Produce {name} design decision records',
        'Draft {name} getting-started guide for developers',
    ],
    'testing': [
        'Create unit test suite for {name} module',
        'Add integration tests covering {name} interactions',
        'Implement property-based tests for {name} invariants',
        'Write regression tests for {name} edge cases',
        'Set up parameterized test matrix for {name}',
    ],
    'refactoring': [
        'Refactor {name} to improve readability and maintainability',
        'Extract shared logic from {name} into reusable helpers',
        'Optimize {name} for reduced computational overhead',
        'Restructure {name} to follow single-responsibility principle',
        'Migrate {name} to updated dependency interfaces',
    ],
    'illustration': [
        'Create system architecture diagram for {name}',
        'Generate data flow illustration for {name} processing',
        'Produce UML class diagram covering {name} hierarchy',
        'Design sequence diagram for {name} interaction flow',
        'Create deployment topology visualization for {name}',
    ],
}

_COMPONENT_NAMES: list[str] = [
    'authentication', 'data_processing', 'api_gateway', 'cache',
    'logger', 'scheduler', 'validator', 'serializer',
    'configuration', 'monitoring', 'notification', 'storage',
]


@dataclass
class TaskSpec:
    """Immutable specification of a single synthetic task within the simulated IT project pipeline."""
    task_id: str
    category: str
    description: str
    dependencies: list[str] = field(default_factory=list)
    expected_duration_s: float = 1.0
    failure_probability: float = 0.0


def _clamp_complexity(complexity: int) -> int:
    """Clamp complexity to the range [_COMPLEXITY_MIN, _COMPLEXITY_MAX]."""
    return max(_COMPLEXITY_MIN, min(complexity, _COMPLEXITY_MAX))


def _generate_description(rng: random.Random, category: str) -> str:
    """Generate a description string from category-specific templates, respecting MAX_DESCRIPTION_LENGTH."""
    templates = _DESCRIPTION_TEMPLATES[category]
    template = rng.choice(templates)
    name = rng.choice(_COMPONENT_NAMES)
    description = template.format(name=name)
    if len(description) > MAX_DESCRIPTION_LENGTH:
        description = description[:MAX_DESCRIPTION_LENGTH]
    return description


def generate_tasks(n: int, complexity: int, seed: int) -> list[TaskSpec]:
    """Generates exactly n synthetic TaskSpec instances whose difficulty scales with complexity.

    Higher complexity increases dependency density, duration, and failure probability.
    Repeated calls with the same parameters produce identical lists.
    Returns an empty list when n is 0.
    """
    if n <= 0:
        return []

    rng = random.Random(seed)
    clamped = _clamp_complexity(complexity)

    # Derive dependency growth rate from available parameters to avoid bare literals
    _num_complexity_levels: int = len(COMPLEXITY_LEVELS)
    _dep_growth: float = MAX_DEPENDENCY_FRACTION / max(1, _num_complexity_levels - 1)

    # Dependency probability grows with complexity, capped at MAX_DEPENDENCY_FRACTION
    dep_prob = min(clamped * _dep_growth, MAX_DEPENDENCY_FRACTION)

    # Duration and failure scaling derived entirely from COMPLEXITY_LEVELS range
    _relative_complexity: float = (clamped - _COMPLEXITY_MIN) / max(1, _COMPLEXITY_RANGE)
    _base_duration: float = 1.0 / max(1, _num_complexity_levels)
    _duration_scale: float = _base_duration / max(1, _COMPLEXITY_RANGE)
    _base_failure: float = 1.0 / max(1, _num_complexity_levels)
    _failure_scale: float = _base_failure / max(1, _COMPLEXITY_RANGE)
    _min_failure: float = _base_failure / max(1, _num_complexity_levels)

    base_duration = _base_duration + _relative_complexity * _duration_scale * _COMPLEXITY_RANGE
    duration = base_duration + rng.random() * base_duration * 0.5

    failure_prob = min(
        _base_failure + _relative_complexity * _failure_scale * _COMPLEXITY_RANGE,
        1.0,
    )
    # Add small per-task jitter
    failure_prob = max(
        _min_failure,
        min(failure_prob * (0.8 + rng.random() * 0.4), 1.0),
    )

    tasks: list[TaskSpec] = []
    for i in range(n):
        task_id = f"task_{i}"
        category = rng.choice(TASK_CATEGORIES)
        description = _generate_description(rng, category)

        # Determine dependencies from previously generated tasks.
        # When complexity is the lowest defined level, dependencies are always empty.
        deps: list[str] = []
        if clamped > _COMPLEXITY_MIN and i > 0 and rng.random() < dep_prob:
            available = list(range(i))
            # Higher complexity allows more dependencies per task
            max_deps = min(1 + (clamped - 1) // 2, i)
            num_deps = min(rng.randint(1, max_deps), i)
            chosen = rng.sample(available, num_deps)
            deps = [f"task_{j}" for j in sorted(chosen)]

        tasks.append(TaskSpec(
            task_id=task_id,
            category=category,
            description=description,
            dependencies=deps,
            expected_duration_s=round(duration, 3),
            failure_probability=round(failure_prob, 4),
        ))

    return tasks
