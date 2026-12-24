import pytest
import json
import numpy as np
from pathlib import Path
from unittest.mock import patch
from metrics import compute_test_pass_rate, compute_code_quality_score, compute_text_consistency, compute_overall_quality, evaluate_all, load_task_results
import parameters

class TestComputeTestPassRate:

    def test_all_passed(self):
        results = {'tests_passed': 10, 'tests_total': 10}
        assert compute_test_pass_rate(results) == pytest.approx(1.0)

    def test_none_passed(self):
        results = {'tests_passed': 0, 'tests_total': 10}
        assert compute_test_pass_rate(results) == pytest.approx(0.0)

    def test_partial_pass(self):
        results = {'tests_passed': 7, 'tests_total': 10}
        assert compute_test_pass_rate(results) == pytest.approx(0.7)

    def test_zero_total_returns_zero(self):
        results = {'tests_passed': 0, 'tests_total': 0}
        assert compute_test_pass_rate(results) == pytest.approx(0.0)

    def test_missing_tests_total_returns_zero(self):
        results = {'tests_passed': 5}
        assert compute_test_pass_rate(results) == pytest.approx(0.0)

    def test_empty_dict_returns_zero(self):
        assert compute_test_pass_rate({}) == pytest.approx(0.0)

    def test_result_in_unit_interval(self):
        results = {'tests_passed': 3, 'tests_total': 5}
        value = compute_test_pass_rate(results)
        assert 0.0 <= value <= 1.0

    def test_clamped_when_passed_exceeds_total(self):
        results = {'tests_passed': 15, 'tests_total': 10}
        value = compute_test_pass_rate(results)
        assert 0.0 <= value <= 1.0

class TestComputeCodeQualityScore:

    def test_returns_value_as_is(self):
        results = {'code_quality': 0.75}
        assert compute_code_quality_score(results) == pytest.approx(0.75)

    def test_perfect_score(self):
        results = {'code_quality': 1.0}
        assert compute_code_quality_score(results) == pytest.approx(1.0)

    def test_zero_score(self):
        results = {'code_quality': 0.0}
        assert compute_code_quality_score(results) == pytest.approx(0.0)

    def test_missing_key_returns_zero(self):
        assert compute_code_quality_score({}) == pytest.approx(0.0)

    def test_non_numeric_value_returns_zero(self):
        results = {'code_quality': 'bad'}
        assert compute_code_quality_score(results) == pytest.approx(0.0)

    def test_clamped_to_upper_bound(self):
        results = {'code_quality': 1.5}
        value = compute_code_quality_score(results)
        assert value <= 1.0

    def test_clamped_to_lower_bound(self):
        results = {'code_quality': -0.3}
        value = compute_code_quality_score(results)
        assert value >= 0.0

class TestComputeTextConsistency:

    def test_returns_value_as_is(self):
        results = {'text_consistency': 0.6}
        assert compute_text_consistency(results) == pytest.approx(0.6)

    def test_perfect_consistency(self):
        results = {'text_consistency': 1.0}
        assert compute_text_consistency(results) == pytest.approx(1.0)

    def test_missing_key_returns_zero(self):
        assert compute_text_consistency({}) == pytest.approx(0.0)

    def test_non_numeric_value_returns_zero(self):
        results = {'text_consistency': None}
        assert compute_text_consistency(results) == pytest.approx(0.0)

    def test_clamped_to_unit_interval(self):
        results = {'text_consistency': 2.0}
        value = compute_text_consistency(results)
        assert 0.0 <= value <= 1.0

class TestComputeOverallQuality:

    def test_formula_uses_parameters_weights(self):
        qw = parameters.QUALITY_WEIGHT
        cw = parameters.CONSISTENCY_WEIGHT
        tw = 1.0 - qw - cw
        results = {'tests_passed': 8, 'tests_total': 10, 'code_quality': 0.9, 'text_consistency': 0.8}
        expected = qw * 0.9 + cw * 0.8 + tw * 0.8
        assert compute_overall_quality(results) == pytest.approx(expected)

    def test_empty_dict_returns_zero(self):
        assert compute_overall_quality({}) == pytest.approx(0.0)

    def test_perfect_results_return_one(self):
        results = {'tests_passed': 5, 'tests_total': 5, 'code_quality': 1.0, 'text_consistency': 1.0}
        assert compute_overall_quality(results) == pytest.approx(1.0)

    def test_result_in_unit_interval(self):
        results = {'tests_passed': 3, 'tests_total': 7, 'code_quality': 0.5, 'text_consistency': 0.4}
        value = compute_overall_quality(results)
        assert 0.0 <= value <= 1.0

    def test_higher_code_quality_increases_score(self):
        base = {'tests_passed': 5, 'tests_total': 10, 'text_consistency': 0.5}
        low = compute_overall_quality({**base, 'code_quality': 0.2})
        high = compute_overall_quality({**base, 'code_quality': 0.9})
        assert high > low

    def test_higher_pass_rate_increases_score(self):
        base = {'code_quality': 0.5, 'text_consistency': 0.5}
        low = compute_overall_quality({**base, 'tests_passed': 2, 'tests_total': 10})
        high = compute_overall_quality({**base, 'tests_passed': 9, 'tests_total': 10})
        assert high > low

class TestEvaluateAll:

    def test_returns_dict_with_all_metric_keys(self):
        results = {'tests_passed': 5, 'tests_total': 10, 'code_quality': 0.7, 'text_consistency': 0.6}
        out = evaluate_all(results)
        assert isinstance(out, dict)
        for metric_name in parameters.METRICS:
            assert metric_name in out

    def test_values_are_floats_in_unit_interval(self):
        results = {'tests_passed': 5, 'tests_total': 10, 'code_quality': 0.7, 'text_consistency': 0.6}
        out = evaluate_all(results)
        for metric_name in parameters.METRICS:
            val = out[metric_name]
            assert isinstance(val, float)
            assert 0.0 <= val <= 1.0

    def test_empty_input_yields_all_zero(self):
        out = evaluate_all({})
        for metric_name in parameters.METRICS:
            assert out[metric_name] == pytest.approx(0.0)

    def test_pass_rate_matches_individual_compute(self):
        results = {'tests_passed': 7, 'tests_total': 10, 'code_quality': 0.8, 'text_consistency': 0.9}
        out = evaluate_all(results)
        expected = compute_test_pass_rate(results)
        assert out['test_pass_rate'] == pytest.approx(expected)

    def test_code_quality_matches_individual_compute(self):
        results = {'tests_passed': 5, 'tests_total': 10, 'code_quality': 0.8, 'text_consistency': 0.9}
        out = evaluate_all(results)
        expected = compute_code_quality_score(results)
        assert out['code_quality'] == pytest.approx(expected)

    def test_text_consistency_matches_individual_compute(self):
        results = {'tests_passed': 5, 'tests_total': 10, 'code_quality': 0.8, 'text_consistency': 0.9}
        out = evaluate_all(results)
        expected = compute_text_consistency(results)
        assert out['text_consistency'] == pytest.approx(expected)

    def test_overall_quality_matches_individual_compute(self):
        results = {'tests_passed': 5, 'tests_total': 10, 'code_quality': 0.8, 'text_consistency': 0.9}
        out = evaluate_all(results)
        expected = compute_overall_quality(results)
        assert out['overall_quality'] == pytest.approx(expected)

class TestLoadTaskResults:

    def test_nonexistent_task_returns_empty_list(self):
        result = load_task_results('__nonexistent_task_id_xyz__')
        assert isinstance(result, list)
        assert len(result) == 0

    def test_loads_valid_json_file(self, tmp_path):
        data = [{'tests_passed': 8, 'tests_total': 10, 'code_quality': 0.85, 'text_consistency': 0.9}]
        file_path = tmp_path / 'my_task.json'
        file_path.write_text(json.dumps(data))
        with patch('metrics.RESULTS_DIR', str(tmp_path)):
            result = load_task_results('my_task')
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]['tests_passed'] == 8
        assert result[0]['tests_total'] == 10
        assert result[0]['code_quality'] == pytest.approx(0.85)
        assert result[0]['text_consistency'] == pytest.approx(0.9)

    def test_loads_multiple_repetitions(self, tmp_path):
        data = [{'tests_passed': 7, 'tests_total': 10, 'code_quality': 0.7, 'text_consistency': 0.8}, {'tests_passed': 9, 'tests_total': 10, 'code_quality': 0.9, 'text_consistency': 0.85}, {'tests_passed': 6, 'tests_total': 10, 'code_quality': 0.6, 'text_consistency': 0.75}]
        file_path = tmp_path / 'multi_rep.json'
        file_path.write_text(json.dumps(data))
        with patch('metrics.RESULTS_DIR', str(tmp_path)):
            result = load_task_results('multi_rep')
        assert len(result) == 3
        for entry in result:
            assert 'tests_passed' in entry
            assert 'tests_total' in entry
            assert 'code_quality' in entry
            assert 'text_consistency' in entry

    def test_invalid_json_returns_empty_list(self, tmp_path):
        file_path = tmp_path / 'broken.json'
        file_path.write_text('not valid json {{[')
        with patch('metrics.RESULTS_DIR', str(tmp_path)):
            result = load_task_results('broken')
        assert isinstance(result, list)
        assert len(result) == 0
