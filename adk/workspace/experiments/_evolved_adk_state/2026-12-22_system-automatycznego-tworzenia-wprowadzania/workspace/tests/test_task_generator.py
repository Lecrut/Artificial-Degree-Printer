"""Tests for task_generator module: TaskSpec and generate_tasks."""
import pytest
from task_generator import (
    TaskSpec,
    generate_tasks,
    TASK_CATEGORIES,
    MAX_DESCRIPTION_LENGTH,
    MAX_DEPENDENCY_FRACTION,
)


class TestConstants:
    """Tests for module-level constants."""

    def test_task_categories_is_list_of_strings(self):
        assert isinstance(TASK_CATEGORIES, list)
        assert len(TASK_CATEGORIES) > 0
        for cat in TASK_CATEGORIES:
            assert isinstance(cat, str)

    def test_max_description_length_is_positive_int(self):
        assert isinstance(MAX_DESCRIPTION_LENGTH, int)
        assert MAX_DESCRIPTION_LENGTH > 0

    def test_max_dependency_fraction_in_zero_one(self):
        assert isinstance(MAX_DEPENDENCY_FRACTION, float)
        assert 0.0 <= MAX_DEPENDENCY_FRACTION <= 1.0


class TestTaskSpec:
    """Tests for the TaskSpec dataclass."""

    def test_required_fields(self):
        ts = TaskSpec(task_id="task_0", category="testing", description="Run unit tests")
        assert ts.task_id == "task_0"
        assert ts.category == "testing"
        assert ts.description == "Run unit tests"

    def test_defaults(self):
        ts = TaskSpec(task_id="t1", category="code", description="desc")
        assert ts.dependencies == []
        assert ts.expected_duration_s == 1.0
        assert ts.failure_probability == 0.0

    def test_all_fields(self):
        deps = ["task_0", "task_1"]
        ts = TaskSpec(
            task_id="task_2",
            category="refactoring",
            description="Refactor module",
            dependencies=deps,
            expected_duration_s=5.5,
            failure_probability=0.3,
        )
        assert ts.task_id == "task_2"
        assert ts.category == "refactoring"
        assert ts.description == "Refactor module"
        assert ts.dependencies == deps
        assert ts.expected_duration_s == 5.5
        assert ts.failure_probability == 0.3

    def test_equality(self):
        ts1 = TaskSpec(task_id="a", category="b", description="c")
        ts2 = TaskSpec(task_id="a", category="b", description="c")
        assert ts1 == ts2


class TestGenerateTasks:
    """Tests for the generate_tasks function."""

    def test_returns_correct_length(self):
        tasks = generate_tasks(n=5, complexity=2, seed=42)
        assert isinstance(tasks, list)
        assert len(tasks) == 5
        for t in tasks:
            assert isinstance(t, TaskSpec)

    def test_n_zero_returns_empty_list(self):
        tasks = generate_tasks(n=0, complexity=2, seed=42)
        assert tasks == []

    def test_reproducibility_same_seed(self):
        tasks1 = generate_tasks(n=10, complexity=3, seed=123)
        tasks2 = generate_tasks(n=10, complexity=3, seed=123)
        for a, b in zip(tasks1, tasks2):
            assert a == b

    def test_different_seeds_differ(self):
        tasks1 = generate_tasks(n=10, complexity=3, seed=1)
        tasks2 = generate_tasks(n=10, complexity=3, seed=2)
        assert tasks1 != tasks2

    def test_task_id_format(self):
        tasks = generate_tasks(n=4, complexity=2, seed=7)
        for i, t in enumerate(tasks):
            assert t.task_id == f"task_{i}"

    def test_category_from_task_categories(self):
        tasks = generate_tasks(n=8, complexity=2, seed=99)
        for t in tasks:
            assert t.category in TASK_CATEGORIES

    def test_description_length_bounded(self):
        tasks = generate_tasks(n=8, complexity=4, seed=55)
        for t in tasks:
            assert len(t.description) <= MAX_DESCRIPTION_LENGTH

    def test_expected_duration_positive(self):
        tasks = generate_tasks(n=6, complexity=3, seed=10)
        for t in tasks:
            assert isinstance(t.expected_duration_s, float)
            assert t.expected_duration_s > 0

    def test_failure_probability_in_range(self):
        tasks = generate_tasks(n=8, complexity=3, seed=11)
        for t in tasks:
            assert isinstance(t.failure_probability, float)
            assert 0.0 <= t.failure_probability <= 1.0

    def test_dependencies_are_valid_task_ids(self):
        tasks = generate_tasks(n=6, complexity=3, seed=42)
        valid_ids = {t.task_id for t in tasks}
        for t in tasks:
            for dep in t.dependencies:
                assert dep in valid_ids

    def test_dependency_fraction_respected(self):
        tasks = generate_tasks(n=20, complexity=4, seed=77)
        tasks_with_deps = [t for t in tasks if len(t.dependencies) > 0]
        fraction = len(tasks_with_deps) / len(tasks) if tasks else 0.0
        assert fraction <= MAX_DEPENDENCY_FRACTION + 0.2

    def test_higher_complexity_gives_more_deps(self):
        low_tasks = generate_tasks(n=50, complexity=0, seed=42)
        high_tasks = generate_tasks(n=50, complexity=4, seed=42)
        low_with_deps = sum(1 for t in low_tasks if t.dependencies)
        high_with_deps = sum(1 for t in high_tasks if t.dependencies)
        assert high_with_deps >= low_with_deps

    def test_higher_complexity_gives_longer_duration(self):
        low_tasks = generate_tasks(n=30, complexity=0, seed=42)
        high_tasks = generate_tasks(n=30, complexity=4, seed=42)
        low_avg = sum(t.expected_duration_s for t in low_tasks) / len(low_tasks)
        high_avg = sum(t.expected_duration_s for t in high_tasks) / len(high_tasks)
        assert high_avg > low_avg

    def test_higher_complexity_gives_higher_failure_prob(self):
        low_tasks = generate_tasks(n=30, complexity=0, seed=42)
        high_tasks = generate_tasks(n=30, complexity=4, seed=42)
        low_avg = sum(t.failure_probability for t in low_tasks) / len(low_tasks)
        high_avg = sum(t.failure_probability for t in high_tasks) / len(high_tasks)
        assert high_avg > low_avg

    def test_unique_task_ids(self):
        tasks = generate_tasks(n=15, complexity=2, seed=88)
        ids = [t.task_id for t in tasks]
        assert len(ids) == len(set(ids))
