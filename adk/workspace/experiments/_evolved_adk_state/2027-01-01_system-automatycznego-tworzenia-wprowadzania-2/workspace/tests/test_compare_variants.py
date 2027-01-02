import math
import pytest
from compare_variants import compare_status_groups, find_disproportionate


class TestCompareStatusGroups:
    def test_three_status_groups_separated(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "replan_count": 3, "total_tokens": 300, "elapsed_seconds": 30, "architecture_cycles": 5},
            {"dataset": "benchmarks", "status": "FAILED", "replan_count": 5, "total_tokens": 500, "elapsed_seconds": 50, "architecture_cycles": 8},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["completed"]["count"] == 1
        assert result["benchmarks"]["gapped"]["count"] == 1
        assert result["benchmarks"]["failed"]["count"] == 1

    def test_completed_with_gaps_in_gapped_group(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_GAPS", "replan_count": 2, "total_tokens": 200, "elapsed_seconds": 20, "architecture_cycles": 3},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["gapped"]["count"] == 1
        assert result["benchmarks"]["completed"]["count"] == 0

    def test_medians_computed_for_completed_group(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 2, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 3},
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 4, "total_tokens": 200, "elapsed_seconds": 20, "architecture_cycles": 5},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["completed"]["total_tokens"]["median"] == 150.0
        assert result["benchmarks"]["completed"]["replan_count"]["median"] == 3.0

    def test_median_is_zero_for_empty_group(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["gapped"]["total_tokens"]["median"] == 0.0
        assert result["benchmarks"]["failed"]["elapsed_seconds"]["median"] == 0.0

    def test_ratio_gapped_to_completed(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "replan_count": 3, "total_tokens": 300, "elapsed_seconds": 30, "architecture_cycles": 6},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["ratio_gapped_to_completed"]["total_tokens"] == 3.0

    def test_ratio_completed_zero_yields_inf(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 0, "elapsed_seconds": 10, "architecture_cycles": 2},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "replan_count": 3, "total_tokens": 300, "elapsed_seconds": 30, "architecture_cycles": 6},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["ratio_gapped_to_completed"]["total_tokens"] == float("inf")

    def test_ratio_completed_empty_yields_nan(self):
        tasks = [
            {"dataset": "benchmarks", "status": "FAILED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
        ]
        result = compare_status_groups(tasks)
        assert math.isnan(result["benchmarks"]["ratio_gapped_to_completed"]["total_tokens"])

    def test_multiple_datasets_independent(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
            {"dataset": "ablation", "status": "COMPLETED", "replan_count": 5, "total_tokens": 500, "elapsed_seconds": 50, "architecture_cycles": 8},
        ]
        result = compare_status_groups(tasks)
        assert result["benchmarks"]["completed"]["total_tokens"]["median"] == 100.0
        assert result["ablation"]["completed"]["total_tokens"]["median"] == 500.0

    def test_deterministic(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "replan_count": 1, "total_tokens": 100, "elapsed_seconds": 10, "architecture_cycles": 2},
            {"dataset": "benchmarks", "status": "FAILED", "replan_count": 3, "total_tokens": 200, "elapsed_seconds": 20, "architecture_cycles": 4},
        ]
        first = compare_status_groups(tasks)
        second = compare_status_groups(tasks)
        assert first == second

    def test_ratio_failed_to_completed(self):
        tasks = [
            {"dataset": "ablation", "status": "COMPLETED", "replan_count": 2, "total_tokens": 100, "elapsed_seconds": 20, "architecture_cycles": 1},
            {"dataset": "ablation", "status": "FAILED", "replan_count": 6, "total_tokens": 400, "elapsed_seconds": 60, "architecture_cycles": 3},
        ]
        result = compare_status_groups(tasks)
        assert result["ablation"]["ratio_failed_to_completed"]["total_tokens"] == 4.0


class TestFindDisproportionate:
    def test_identifies_disproportionate_task(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100, "task_id": "c1"},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100, "task_id": "c2"},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "total_tokens": 500, "task_id": "g1"},
        ]
        result = find_disproportionate(tasks)
        assert len(result) == 1
        assert result[0]["task_id"] == "g1"

    def test_completed_not_included(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100, "task_id": "c1"},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 10000, "task_id": "c2"},
        ]
        result = find_disproportionate(tasks)
        assert len(result) == 0

    def test_below_threshold_not_included(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_GAPS", "total_tokens": 250},
        ]
        result = find_disproportionate(tasks)
        assert len(result) == 0

    def test_empty_completed_returns_empty(self):
        tasks = [
            {"dataset": "benchmarks", "status": "FAILED", "total_tokens": 500},
        ]
        result = find_disproportionate(tasks)
        assert result == []

    def test_zero_median_returns_empty(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 0},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 0},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "total_tokens": 1000},
        ]
        result = find_disproportionate(tasks)
        assert result == []

    def test_sorted_descending_by_total_tokens(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "FAILED", "total_tokens": 5000},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "total_tokens": 2000},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_GAPS", "total_tokens": 800},
        ]
        result = find_disproportionate(tasks)
        tokens = [t["total_tokens"] for t in result]
        assert tokens == sorted(tokens, reverse=True)

    def test_preserves_all_keys(self):
        task = {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "total_tokens": 400, "task_id": "x", "extra": "val"}
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            task,
        ]
        result = find_disproportionate(tasks)
        assert len(result) == 1
        assert result[0]["extra"] == "val"
        assert result[0]["task_id"] == "x"

    def test_deterministic(self):
        tasks = [
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "COMPLETED", "total_tokens": 100},
            {"dataset": "benchmarks", "status": "FAILED", "total_tokens": 1000},
            {"dataset": "benchmarks", "status": "COMPLETED_WITH_FAILURES", "total_tokens": 800},
        ]
        first = find_disproportionate(tasks)
        second = find_disproportionate(tasks)
        assert first == second
