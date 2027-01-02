import pytest
from metrics_computer import (
    compute_tokens_per_task,
    compute_replan_cycles,
    compute_test_pass_rate,
    compute_completion_rate,
    compute_all_metrics,
)


def _make_tasks(n, total_tokens=100, replan_cycles=0, tests_passed=5, tests_total=10, completed=True):
    return [
        {
            "total_tokens": total_tokens,
            "replan_cycles": replan_cycles,
            "tests_passed": tests_passed,
            "tests_total": tests_total,
            "completed": completed,
        }
        for _ in range(n)
    ]


class TestComputeTokensPerTask:
    def test_empty_returns_zero(self):
        assert compute_tokens_per_task([]) == 0.0

    def test_single_task(self):
        tasks = _make_tasks(1, total_tokens=200.0)
        assert compute_tokens_per_task(tasks) == pytest.approx(200.0)

    def test_multiple_tasks_mean(self):
        tasks = [
            {"total_tokens": 100.0},
            {"total_tokens": 200.0},
            {"total_tokens": 300.0},
        ]
        expected = (100.0 + 200.0 + 300.0) / 3
        assert compute_tokens_per_task(tasks) == pytest.approx(expected)

    def test_non_negative_result(self):
        tasks = _make_tasks(3, total_tokens=50.0)
        assert compute_tokens_per_task(tasks) >= 0.0


class TestComputeReplanCycles:
    def test_empty_returns_zero(self):
        assert compute_replan_cycles([]) == 0.0

    def test_odd_count_returns_middle_value(self):
        tasks = [
            {"replan_cycles": 1},
            {"replan_cycles": 3},
            {"replan_cycles": 5},
        ]
        assert compute_replan_cycles(tasks) == pytest.approx(3.0)

    def test_even_count_returns_fractional_median(self):
        tasks = [
            {"replan_cycles": 1},
            {"replan_cycles": 2},
            {"replan_cycles": 4},
            {"replan_cycles": 6},
        ]
        expected = (2 + 4) / 2
        assert compute_replan_cycles(tasks) == pytest.approx(expected)

    def test_non_negative_result(self):
        tasks = _make_tasks(3, replan_cycles=2)
        assert compute_replan_cycles(tasks) >= 0.0


class TestComputeTestPassRate:
    def test_empty_returns_zero(self):
        assert compute_test_pass_rate([]) == 0.0

    def test_all_passed(self):
        tasks = _make_tasks(3, tests_passed=10, tests_total=10)
        assert compute_test_pass_rate(tasks) == pytest.approx(1.0)

    def test_partial_pass(self):
        tasks = [
            {"tests_passed": 3, "tests_total": 10},
            {"tests_passed": 5, "tests_total": 10},
        ]
        expected = (3 + 5) / (10 + 10)
        assert compute_test_pass_rate(tasks) == pytest.approx(expected)

    def test_zero_total_returns_zero(self):
        tasks = [
            {"tests_passed": 0, "tests_total": 0},
            {"tests_passed": 0, "tests_total": 0},
        ]
        assert compute_test_pass_rate(tasks) == 0.0

    def test_result_in_unit_interval(self):
        tasks = _make_tasks(5, tests_passed=7, tests_total=10)
        rate = compute_test_pass_rate(tasks)
        assert 0.0 <= rate <= 1.0


class TestComputeCompletionRate:
    def test_empty_returns_zero(self):
        assert compute_completion_rate([]) == 0.0

    def test_all_completed(self):
        tasks = _make_tasks(4, completed=True)
        assert compute_completion_rate(tasks) == pytest.approx(1.0)

    def test_none_completed(self):
        tasks = _make_tasks(4, completed=False)
        assert compute_completion_rate(tasks) == pytest.approx(0.0)

    def test_partial_completion(self):
        tasks = [
            {"completed": True},
            {"completed": True},
            {"completed": False},
            {"completed": False},
        ]
        expected = 2 / 4
        assert compute_completion_rate(tasks) == pytest.approx(expected)

    def test_result_in_unit_interval(self):
        tasks = _make_tasks(3, completed=True)
        rate = compute_completion_rate(tasks)
        assert 0.0 <= rate <= 1.0


class TestComputeAllMetrics:
    def test_returns_all_five_keys(self):
        tasks = _make_tasks(2)
        result = compute_all_metrics(tasks, "baseline")
        assert set(result.keys()) == {
            "variant",
            "tokens_per_task",
            "replan_cycles",
            "test_pass_rate",
            "completion_rate",
        }

    def test_variant_is_string(self):
        tasks = _make_tasks(1)
        result = compute_all_metrics(tasks, "experimental")
        assert result["variant"] == "experimental"

    def test_values_match_individual_functions(self):
        tasks = _make_tasks(3, total_tokens=150.0, replan_cycles=2, tests_passed=8, tests_total=10, completed=True)
        result = compute_all_metrics(tasks, "v")
        assert result["tokens_per_task"] == pytest.approx(compute_tokens_per_task(tasks))
        assert result["replan_cycles"] == pytest.approx(compute_replan_cycles(tasks))
        assert result["test_pass_rate"] == pytest.approx(compute_test_pass_rate(tasks))
        assert result["completion_rate"] == pytest.approx(compute_completion_rate(tasks))

    def test_empty_tasks_all_zero(self):
        result = compute_all_metrics([], "empty_variant")
        assert result["variant"] == "empty_variant"
        assert result["tokens_per_task"] == 0.0
        assert result["replan_cycles"] == 0.0
        assert result["test_pass_rate"] == 0.0
        assert result["completion_rate"] == 0.0

    def test_positive_tokens_detected(self):
        tasks = _make_tasks(2, total_tokens=500.0)
        result = compute_all_metrics(tasks, "variant_a")
        assert result["tokens_per_task"] > 0.0

    def test_positive_completion_detected(self):
        tasks = _make_tasks(3, completed=True)
        result = compute_all_metrics(tasks, "variant_b")
        assert result["completion_rate"] > 0.0
