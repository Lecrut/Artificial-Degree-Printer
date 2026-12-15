import pytest
import numpy as np
from experiment_helpers import aggregate_strategy_results, run_random_baseline
from parameters import N_RANDOM_EPISODES


class TestAggregateStrategyResults:
    def test_empty_input_returns_empty_list(self):
        result = aggregate_strategy_results([])
        assert isinstance(result, list)
        assert len(result) == 0

    def test_single_group_correct_aggregation(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "win_rate", "value": 0.6, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
            {"method": "q_learning", "metric": "win_rate", "value": 0.7, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
            {"method": "q_learning", "metric": "win_rate", "value": 0.8, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
        ]
        result = aggregate_strategy_results(raw)
        group_rows = [r for r in result if r["setting"] == "epsilon_greedy"]
        assert len(group_rows) == 1
        row = group_rows[0]
        assert row["method"] == "q_learning"
        assert row["metric"] == "win_rate"
        assert row["setting"] == "epsilon_greedy"
        val = row["value"]
        assert val is not None
        assert isinstance(val, (float, np.floating))
        assert abs(float(val) - 0.7) < 1e-9
        assert row["n_runs"] == 3
        std = row["std_dev"]
        assert std is not None
        assert isinstance(std, (float, np.floating))
        assert abs(float(std) - float(np.std([0.6, 0.7, 0.8], ddof=1))) < 1e-9

    def test_overall_aggregate_has_empty_setting(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "win_rate", "value": 0.5, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
            {"method": "q_learning", "metric": "win_rate", "value": 0.7, "std_dev": None, "n_runs": None, "setting": "softmax"},
        ]
        result = aggregate_strategy_results(raw)
        overall = [r for r in result if r["setting"] == ""]
        assert len(overall) == 1
        val = overall[0]["value"]
        assert val is not None
        assert isinstance(val, (float, np.floating))
        assert abs(float(val) - 0.6) < 1e-9
        assert overall[0]["n_runs"] == 2
        assert overall[0]["method"] == "q_learning"
        assert overall[0]["metric"] == "win_rate"

    def test_multiple_groups_separate_by_setting(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "win_rate", "value": 0.3, "std_dev": None, "n_runs": None, "setting": "strategy_a"},
            {"method": "q_learning", "metric": "win_rate", "value": 0.6, "std_dev": None, "n_runs": None, "setting": "strategy_b"},
        ]
        result = aggregate_strategy_results(raw)
        settings = sorted([r["setting"] for r in result if r["setting"] != ""])
        assert settings == ["strategy_a", "strategy_b"]
        sa = next(r for r in result if r["setting"] == "strategy_a")
        sb = next(r for r in result if r["setting"] == "strategy_b")
        assert sa["value"] == 0.3
        assert sb["value"] == 0.6

    def test_single_value_std_dev_is_zero(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "win_rate", "value": 0.9, "std_dev": None, "n_runs": None, "setting": "fixed_eps"},
        ]
        result = aggregate_strategy_results(raw)
        group = next(r for r in result if r["setting"] == "fixed_eps")
        assert group["std_dev"] == 0.0
        assert group["n_runs"] == 1

    def test_all_none_values_produces_none_aggregate(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": None, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": None, "std_dev": None, "n_runs": None, "setting": "epsilon_greedy"},
        ]
        result = aggregate_strategy_results(raw)
        group = next(r for r in result if r["setting"] == "epsilon_greedy")
        assert group["value"] is None
        assert group["std_dev"] is None
        assert group["n_runs"] == 0

    def test_mixed_none_and_values_filters_correctly(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": 100.0, "std_dev": None, "n_runs": None, "setting": "decay"},
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": None, "std_dev": None, "n_runs": None, "setting": "decay"},
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": 200.0, "std_dev": None, "n_runs": None, "setting": "decay"},
        ]
        result = aggregate_strategy_results(raw)
        group = next(r for r in result if r["setting"] == "decay")
        assert group["n_runs"] == 2
        val = group["value"]
        assert val is not None
        assert isinstance(val, (float, np.floating))
        assert abs(float(val) - 150.0) < 1e-9
        std = group["std_dev"]
        assert std is not None
        assert isinstance(std, (float, np.floating))
        assert abs(float(std) - float(np.std([100.0, 200.0], ddof=1))) < 1e-9

    def test_output_schema_keys_present(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "random", "metric": "win_rate", "value": 0.33, "std_dev": None, "n_runs": None, "setting": ""},
        ]
        result = aggregate_strategy_results(raw)
        assert len(result) >= 1
        for row in result:
            assert "method" in row
            assert "metric" in row
            assert "value" in row
            assert "std_dev" in row
            assert "n_runs" in row
            assert "setting" in row

    def test_multiple_metrics_produce_separate_groups(self):
        raw: list[dict[str, str | float | None]] = [
            {"method": "q_learning", "metric": "win_rate", "value": 0.5, "std_dev": None, "n_runs": None, "setting": "greedy"},
            {"method": "q_learning", "metric": "episodes_to_threshold", "value": 500.0, "std_dev": None, "n_runs": None, "setting": "greedy"},
        ]
        result = aggregate_strategy_results(raw)
        greedy_rows = [r for r in result if r["setting"] == "greedy"]
        metrics = sorted([r["metric"] for r in greedy_rows])
        assert metrics == ["episodes_to_threshold", "win_rate"]


class TestRunRandomBaseline:
    def test_returns_dict_with_correct_keys(self):
        result = run_random_baseline()
        assert isinstance(result, dict)
        expected_keys = {"method", "metric", "value", "std_dev", "n_runs", "setting"}
        assert set(result.keys()) == expected_keys

    def test_method_is_random(self):
        result = run_random_baseline()
        assert result["method"] == "random"

    def test_metric_is_win_rate(self):
        result = run_random_baseline()
        assert result["metric"] == "win_rate"

    def test_value_is_valid_win_rate(self):
        result = run_random_baseline()
        assert isinstance(result["value"], float)
        assert 0.0 <= result["value"] <= 1.0

    def test_deterministic_with_fixed_seeds(self):
        result1 = run_random_baseline()
        result2 = run_random_baseline()
        assert result1["value"] == result2["value"]
        assert result1["method"] == result2["method"]
        assert result1["metric"] == result2["metric"]

    def test_value_differs_from_trivial_zero_or_one(self):
        result = run_random_baseline()
        assert result["value"] != 0.0
        assert result["value"] != 1.0

    def test_setting_is_empty_string(self):
        result = run_random_baseline()
        assert result["setting"] == ""

    def test_std_dev_and_n_runs_are_none(self):
        result = run_random_baseline()
        assert result["std_dev"] is None
        assert result["n_runs"] is None
