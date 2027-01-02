import statistics

import pytest

from compute_metrics import aggregate_metrics


def _make_task(
    status: str = "COMPLETED",
    replan_count: int = 0,
    total_tokens: int = 1000,
    elapsed_seconds: float = 10.0,
    architecture_cycles: int = 0,
) -> dict:
    """Helper that builds a minimal normalised task dict."""
    return {
        "status": status,
        "replan_count": replan_count,
        "total_tokens": total_tokens,
        "elapsed_seconds": elapsed_seconds,
        "architecture_cycles": architecture_cycles,
    }


class TestAggregateMetrics:
    """Tests for aggregate_metrics()."""

    def test_returns_dict_with_exactly_five_keys(self) -> None:
        tasks = [_make_task()]
        result = aggregate_metrics(tasks)
        assert isinstance(result, dict)
        assert set(result.keys()) == {
            "median_replan_count",
            "median_total_tokens",
            "median_elapsed_seconds",
            "median_repair_cycles",
            "completion_rate",
        }

    def test_empty_list_returns_all_zeros(self) -> None:
        result = aggregate_metrics([])
        for key in result:
            assert result[key] == 0.0, f"Expected 0.0 for key {key} on empty input"

    def test_all_values_are_floats(self) -> None:
        tasks = [_make_task(replan_count=1, total_tokens=500, elapsed_seconds=5.0, architecture_cycles=2)]
        result = aggregate_metrics(tasks)
        for key, value in result.items():
            assert isinstance(value, float), f"{key} is {type(value)}, expected float"

    def test_completion_rate_all_completed(self) -> None:
        tasks = [_make_task(status="COMPLETED"), _make_task(status="COMPLETED")]
        result = aggregate_metrics(tasks)
        assert result["completion_rate"] == 1.0

    def test_completion_rate_none_completed(self) -> None:
        tasks = [_make_task(status="FAILED"), _make_task(status="ERROR")]
        result = aggregate_metrics(tasks)
        assert result["completion_rate"] == 0.0

    def test_completion_rate_partial(self) -> None:
        tasks = [
            _make_task(status="COMPLETED"),
            _make_task(status="COMPLETED_WITH_FAILURES"),
            _make_task(status="FAILED"),
            _make_task(status="IN_PROGRESS"),
        ]
        result = aggregate_metrics(tasks)
        # 2 out of 4 tasks have status starting with COMPLETED
        assert result["completion_rate"] == 0.5

    def test_completion_rate_prefix_matching(self) -> None:
        """Statuses starting with 'COMPLETED' count as completed."""
        tasks = [
            _make_task(status="COMPLETED"),
            _make_task(status="COMPLETED_WITH_FAILURES"),
            _make_task(status="COMPLETED_SUCCESSFULLY"),
        ]
        result = aggregate_metrics(tasks)
        assert result["completion_rate"] == 1.0

    def test_median_computation_single_task(self) -> None:
        tasks = [
            _make_task(
                replan_count=3,
                total_tokens=2000,
                elapsed_seconds=42.5,
                architecture_cycles=7,
            )
        ]
        result = aggregate_metrics(tasks)
        assert result["median_replan_count"] == 3.0
        assert result["median_total_tokens"] == 2000.0
        assert result["median_elapsed_seconds"] == 42.5
        assert result["median_repair_cycles"] == 7.0

    def test_median_computation_multiple_tasks(self) -> None:
        """Verify median against statistics.median on known values."""
        tasks = [
            _make_task(replan_count=1, total_tokens=100, elapsed_seconds=1.0, architecture_cycles=1),
            _make_task(replan_count=5, total_tokens=300, elapsed_seconds=5.0, architecture_cycles=3),
            _make_task(replan_count=3, total_tokens=200, elapsed_seconds=3.0, architecture_cycles=2),
        ]
        result = aggregate_metrics(tasks)
        replan_values = [1, 5, 3]
        token_values = [100, 300, 200]
        elapsed_values = [1.0, 5.0, 3.0]
        cycle_values = [1, 3, 2]

        assert result["median_replan_count"] == float(statistics.median(replan_values))
        assert result["median_total_tokens"] == float(statistics.median(token_values))
        assert result["median_elapsed_seconds"] == float(statistics.median(elapsed_values))
        assert result["median_repair_cycles"] == float(statistics.median(cycle_values))

    def test_median_even_number_of_tasks(self) -> None:
        """With an even count, median is the average of the two middle values."""
        tasks = [
            _make_task(replan_count=1, total_tokens=100, elapsed_seconds=1.0, architecture_cycles=0),
            _make_task(replan_count=2, total_tokens=200, elapsed_seconds=2.0, architecture_cycles=2),
            _make_task(replan_count=4, total_tokens=400, elapsed_seconds=4.0, architecture_cycles=4),
            _make_task(replan_count=6, total_tokens=600, elapsed_seconds=6.0, architecture_cycles=6),
        ]
        result = aggregate_metrics(tasks)
        # median of [1, 2, 4, 6] = (2+4)/2 = 3.0
        assert result["median_replan_count"] == 3.0
        # median of [100, 200, 400, 600] = (200+400)/2 = 300.0
        assert result["median_total_tokens"] == 300.0
        # median of [1.0, 2.0, 4.0, 6.0] = 3.0
        assert result["median_elapsed_seconds"] == 3.0
        # median of [0, 2, 4, 6] = 3.0
        assert result["median_repair_cycles"] == 3.0

    def test_determinism_same_input_same_output(self) -> None:
        tasks = [
            _make_task(replan_count=2, total_tokens=500, elapsed_seconds=10.0, architecture_cycles=1),
            _make_task(replan_count=4, total_tokens=300, elapsed_seconds=20.0, architecture_cycles=3),
        ]
        result_a = aggregate_metrics(tasks)
        result_b = aggregate_metrics(tasks)
        assert result_a == result_b

    def test_determinism_independent_of_input_order(self) -> None:
        """Median is order-independent; two permutations give same result."""
        task_a = _make_task(replan_count=1, total_tokens=100, elapsed_seconds=1.0, architecture_cycles=1)
        task_b = _make_task(replan_count=5, total_tokens=500, elapsed_seconds=5.0, architecture_cycles=5)
        task_c = _make_task(replan_count=3, total_tokens=300, elapsed_seconds=3.0, architecture_cycles=3)
        result_forward = aggregate_metrics([task_a, task_b, task_c])
        result_reverse = aggregate_metrics([task_c, task_b, task_a])
        assert result_forward == result_reverse

    def test_completion_rate_boundary_zero(self) -> None:
        tasks = [_make_task(status="COMPLETED"), _make_task(status="FAILED")]
        result = aggregate_metrics(tasks)
        assert 0.0 <= result["completion_rate"] <= 1.0
        assert result["completion_rate"] == pytest.approx(0.5)

    def test_nonzero_median_values_propagate(self) -> None:
        """A concrete scenario: ensure non-trivial medians are computed correctly."""
        tasks = [
            _make_task(replan_count=0, total_tokens=0, elapsed_seconds=0.0, architecture_cycles=0, status="COMPLETED"),
            _make_task(replan_count=10, total_tokens=10000, elapsed_seconds=100.0, architecture_cycles=5, status="FAILED"),
        ]
        result = aggregate_metrics(tasks)
        assert result["median_replan_count"] == float(statistics.median([0, 10]))
        assert result["median_total_tokens"] == float(statistics.median([0, 10000]))
        assert result["median_elapsed_seconds"] == float(statistics.median([0.0, 100.0]))
        assert result["median_repair_cycles"] == float(statistics.median([0, 5]))
        assert result["completion_rate"] == 0.5
