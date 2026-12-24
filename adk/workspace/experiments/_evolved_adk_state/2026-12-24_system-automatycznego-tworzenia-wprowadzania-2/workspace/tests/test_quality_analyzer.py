import pytest
import math
from adk_params import BENCHMARK_TASKS
from quality_analyzer import compute_quality_metrics, normalize_metrics, QUALITY_METRIC_NAMES


class TestQualityMetricNames:
    def test_is_list_of_strings(self):
        assert isinstance(QUALITY_METRIC_NAMES, list)
        for name in QUALITY_METRIC_NAMES:
            assert isinstance(name, str)

    def test_contains_core_metrics(self):
        for m in ("win_rate", "f1_score", "accuracy", "suboptimality"):
            assert m in QUALITY_METRIC_NAMES

    def test_no_duplicates(self):
        assert len(QUALITY_METRIC_NAMES) == len(set(QUALITY_METRIC_NAMES))


def _make_row(metric: str, value: float, method: str = "A",
              setting: str = "", std: float | None = None,
              n: int = 3) -> dict:
    row: dict = {
        "method": method,
        "metric": metric,
        "setting": setting,
        "value": str(value),
    }
    if std is not None:
        row["std_dev"] = str(std)
    if n is not None:
        row["n_runs"] = str(n)
    return row


class TestNormalizeMetrics:
    def test_empty_input(self):
        assert normalize_metrics([]) == []

    def test_returns_aggregate_rows(self):
        rows = [_make_row("win_rate", 0.8)]
        result = normalize_metrics(rows)
        assert isinstance(result, list)
        assert len(result) >= 1
        agg = result[0]
        assert isinstance(agg["value"], float)
        assert isinstance(agg["method"], str)
        assert isinstance(agg["metric"], str)
        assert isinstance(agg["setting"], str)

    def test_value_is_float(self):
        rows = [_make_row("accuracy", 0.75, method="m1")]
        result = normalize_metrics(rows)
        assert len(result) >= 1
        assert isinstance(result[0]["value"], float)
        assert abs(result[0]["value"] - 0.75) < 1e-9

    def test_negative_and_extreme_values(self):
        rows = [
            _make_row("avg_reward", -3.14, method="m1"),
            _make_row("avg_reward", 1e6, method="m2"),
        ]
        result = normalize_metrics(rows)
        assert len(result) >= 2
        values = sorted(r["value"] for r in result)
        assert values[0] < 0
        assert values[1] > 0

    def test_unparseable_value_dropped(self):
        rows = [
            _make_row("win_rate", 0.5),
            {"method": "B", "metric": "win_rate", "setting": "",
             "value": "N/A"},
        ]
        result = normalize_metrics(rows)
        for row in result:
            assert isinstance(row["value"], float)
            assert not math.isnan(row["value"])

    def test_multiple_methods_preserved(self):
        rows = [
            _make_row("f1_score", 0.9, method="A"),
            _make_row("f1_score", 0.7, method="B"),
            _make_row("f1_score", 0.5, method="C"),
        ]
        result = normalize_metrics(rows)
        methods = {r["method"] for r in result}
        assert len(methods) >= 3

    def test_multiple_metrics_preserved(self):
        rows = [
            _make_row("win_rate", 0.8, method="A"),
            _make_row("accuracy", 0.9, method="A"),
            _make_row("f1_score", 0.85, method="A"),
        ]
        result = normalize_metrics(rows)
        metrics = {r["metric"] for r in result}
        assert len(metrics) >= 3

    def test_n_runs_is_int(self):
        rows = [_make_row("accuracy", 0.6, n=5)]
        result = normalize_metrics(rows)
        if result:
            assert isinstance(result[0]["n_runs"], int)

    def test_std_dev_is_float_or_none(self):
        rows = [_make_row("accuracy", 0.6, std=0.1)]
        result = normalize_metrics(rows)
        if result:
            sd = result[0]["std_dev"]
            assert sd is None or isinstance(sd, float)

    def test_aggregate_setting_rows_selected(self):
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
            _make_row("win_rate", 0.7, method="A", setting="easy"),
        ]
        result = normalize_metrics(rows)
        for row in result:
            assert isinstance(row["setting"], str)


class TestComputeQualityMetrics:
    def test_returns_dict(self):
        task_data: list[tuple[str, list[dict]]] = []
        result = compute_quality_metrics(task_data)
        assert isinstance(result, dict)

    def test_empty_task_data(self):
        result = compute_quality_metrics([])
        assert isinstance(result, dict)

    def test_task_with_no_rows(self):
        task_id = BENCHMARK_TASKS[0]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, []),
        ]
        result = compute_quality_metrics(task_data)
        assert isinstance(result, dict)
        assert task_id in result
        entry = result[task_id]
        assert isinstance(entry["task_id"], str)
        assert entry["has_results"] is False
        assert entry["method_count"] == 0
        for metric_name, val in entry["quality_metrics"].items():
            assert val is None, (
                f"Expected None for metric {metric_name} "
                f"when no results rows exist"
            )

    def test_task_with_rows_has_results(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
            _make_row("accuracy", 0.9, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        assert task_id in result
        entry = result[task_id]
        assert entry["has_results"] is True
        assert entry["method_count"] >= 1

    def test_quality_metrics_keys_match_names(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        assert set(entry["quality_metrics"].keys()) == set(QUALITY_METRIC_NAMES)

    def test_present_metric_is_not_none(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        wr = entry["quality_metrics"].get("win_rate")
        assert wr is not None, "win_rate should be computed from aggregate rows"
        assert isinstance(wr, float)

    def test_absent_metric_is_none(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        absent = [
            m for m in QUALITY_METRIC_NAMES
            if m not in ("win_rate",)
        ]
        for m in absent:
            val = entry["quality_metrics"].get(m)
            assert val is None, (
                f"Metric {m} was not in input rows, expected None"
            )

    def test_win_rate_value_correctness(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 1.0, method="A", setting=""),
            _make_row("win_rate", 1.0, method="B", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        wr = entry["quality_metrics"]["win_rate"]
        assert wr is not None
        assert isinstance(wr, float)
        assert abs(wr - 1.0) < 1e-6, (
            f"Expected avg win_rate ~1.0, got {wr}"
        )

    def test_avg_across_methods(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 1.0, method="A", setting=""),
            _make_row("win_rate", 0.0, method="B", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        wr = entry["quality_metrics"]["win_rate"]
        assert wr is not None
        assert abs(wr - 0.5) < 1e-6, (
            f"Expected avg win_rate ~0.5, got {wr}"
        )

    def test_method_count(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
            _make_row("win_rate", 0.6, method="B", setting=""),
            _make_row("win_rate", 0.7, method="C", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        assert result[task_id]["method_count"] == 3

    def test_multiple_tasks(self):
        t1, t2 = BENCHMARK_TASKS[0], BENCHMARK_TASKS[1]
        rows_t1 = [_make_row("win_rate", 0.9, method="A", setting="")]
        rows_t2 = [_make_row("accuracy", 0.7, method="B", setting="")]
        task_data: list[tuple[str, list[dict]]] = [
            (t1, rows_t1),
            (t2, rows_t2),
        ]
        result = compute_quality_metrics(task_data)
        assert t1 in result
        assert t2 in result
        assert result[t1]["quality_metrics"]["win_rate"] is not None
        assert result[t1]["quality_metrics"]["accuracy"] is None
        assert result[t2]["quality_metrics"]["accuracy"] is not None
        assert result[t2]["quality_metrics"]["win_rate"] is None

    def test_mixed_empty_and_populated(self):
        t1, t2 = BENCHMARK_TASKS[0], BENCHMARK_TASKS[1]
        rows = [_make_row("f1_score", 0.85, method="A", setting="")]
        task_data: list[tuple[str, list[dict]]] = [
            (t1, []),
            (t2, rows),
        ]
        result = compute_quality_metrics(task_data)
        assert result[t1]["has_results"] is False
        assert result[t2]["has_results"] is True

    def test_aggregate_count(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.8, method="A", setting=""),
            _make_row("accuracy", 0.9, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        entry = result[task_id]
        assert isinstance(entry["aggregate_count"], int)
        assert entry["aggregate_count"] >= 1

    def test_deterministic(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.7, method="A", setting=""),
            _make_row("accuracy", 0.6, method="B", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        r1 = compute_quality_metrics(task_data)
        r2 = compute_quality_metrics(task_data)
        assert r1 == r2

    def test_suboptimality_not_derived(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("win_rate", 0.9, method="A", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        subopt = result[task_id]["quality_metrics"]["suboptimality"]
        assert subopt is None, (
            "suboptimality was not in input rows; it must not be derived"
        )

    def test_suboptimality_present_kept_as_is(self):
        task_id = BENCHMARK_TASKS[0]
        rows = [
            _make_row("suboptimality", 0.15, method="A", setting=""),
            _make_row("suboptimality", 0.25, method="B", setting=""),
        ]
        task_data: list[tuple[str, list[dict]]] = [
            (task_id, rows),
        ]
        result = compute_quality_metrics(task_data)
        subopt = result[task_id]["quality_metrics"]["suboptimality"]
        assert subopt is not None
        assert isinstance(subopt, float)
        assert abs(subopt - 0.20) < 1e-6
