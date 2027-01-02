import json
import pytest
from data_loader import (
    ABLATION_RESULTS_PATH,
    BENCHMARK_RESULTS_PATH,
    TASKS_KEY,
    TASK_ID_KEY,
    DOMAIN_KEY,
    TOTAL_TOKENS_KEY,
    REPLAN_CYCLES_KEY,
    TESTS_PASSED_KEY,
    TESTS_TOTAL_KEY,
    COMPLETED_KEY,
    VARIANT_FIELD_KEY,
    VARIANT_FULL_HARNESS,
    VARIANT_WITHOUT_HYPERGRAPH,
    ALT_FIELDS,
    STATUS_COMPLETED,
    load_ablation_results,
    load_benchmark_results,
    extract_task_record,
    assign_variant,
)


class TestConstants:
    """Declared path constants are strings and point to expected locations."""

    def test_ablation_path_is_str(self):
        assert isinstance(ABLATION_RESULTS_PATH, str)

    def test_benchmark_path_is_str(self):
        assert isinstance(BENCHMARK_RESULTS_PATH, str)

    def test_paths_differ(self):
        assert ABLATION_RESULTS_PATH != BENCHMARK_RESULTS_PATH

    def test_ablation_path_contains_ablation(self):
        assert 'ablation' in ABLATION_RESULTS_PATH.lower()

    def test_benchmark_path_contains_benchmarks(self):
        assert 'benchmark' in BENCHMARK_RESULTS_PATH.lower()

    def test_tasks_key_is_str(self):
        assert isinstance(TASKS_KEY, str)
        assert TASKS_KEY == 'tasks'

    def test_variant_constants_are_distinct(self):
        assert VARIANT_FULL_HARNESS != VARIANT_WITHOUT_HYPERGRAPH

    def test_alt_fields_has_four_keys(self):
        assert isinstance(ALT_FIELDS, dict)
        assert set(ALT_FIELDS.keys()) == {'total_tokens', 'replan_cycles', 'tests_passed', 'tests_total'}

    def test_alt_fields_values_are_lists(self):
        for key, alt_list in ALT_FIELDS.items():
            assert isinstance(alt_list, list)
            assert len(alt_list) >= 1

    def test_status_completed_is_str(self):
        assert isinstance(STATUS_COMPLETED, str)


class TestLoadAblationResults:
    """Tests for load_ablation_results."""

    def test_returns_task_list(self, tmp_path):
        tasks = [{'task_id': 't1', 'domain': 'ML', 'total_tokens': 100}]
        p = tmp_path / 'ablation.json'
        p.write_text(json.dumps({TASKS_KEY: tasks}), encoding='utf-8')
        result = load_ablation_results(str(p))
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0][TASKS_KEY[:5] + '_id' if False else 'task_id'] == 't1'

    def test_empty_tasks_returns_empty_list(self, tmp_path):
        p = tmp_path / 'ablation.json'
        p.write_text(json.dumps({TASKS_KEY: []}), encoding='utf-8')
        result = load_ablation_results(str(p))
        assert result == []

    def test_multiple_tasks_preserved(self, tmp_path):
        tasks = [{'task_id': f't{i}', 'domain': 'D', 'total_tokens': i * 10} for i in range(5)]
        p = tmp_path / 'ablation.json'
        p.write_text(json.dumps({TASKS_KEY: tasks}), encoding='utf-8')
        result = load_ablation_results(str(p))
        assert len(result) == 5
        assert result[3]['task_id'] == 't3'

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_ablation_results('/nonexistent/path/ablation.json')

    def test_invalid_json_raises(self, tmp_path):
        p = tmp_path / 'bad.json'
        p.write_text('{not valid json', encoding='utf-8')
        with pytest.raises(json.JSONDecodeError):
            load_ablation_results(str(p))

    def test_missing_tasks_key_raises(self, tmp_path):
        p = tmp_path / 'no_tasks.json'
        p.write_text(json.dumps({'status': 'COMPLETED'}), encoding='utf-8')
        with pytest.raises(KeyError):
            load_ablation_results(str(p))


class TestLoadBenchmarkResults:
    """Tests for load_benchmark_results."""

    def test_returns_task_list(self, tmp_path):
        tasks = [{'task_id': 'b1', 'domain': 'NLP', 'total_tokens': 200}]
        p = tmp_path / 'bench.json'
        p.write_text(json.dumps({TASKS_KEY: tasks}), encoding='utf-8')
        result = load_benchmark_results(str(p))
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0]['task_id'] == 'b1'

    def test_empty_tasks_returns_empty_list(self, tmp_path):
        p = tmp_path / 'bench.json'
        p.write_text(json.dumps({TASKS_KEY: []}), encoding='utf-8')
        result = load_benchmark_results(str(p))
        assert result == []

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_benchmark_results('/nonexistent/path/bench.json')

    def test_invalid_json_raises(self, tmp_path):
        p = tmp_path / 'bad.json'
        p.write_text('[[[broken', encoding='utf-8')
        with pytest.raises(json.JSONDecodeError):
            load_benchmark_results(str(p))

    def test_missing_tasks_key_raises(self, tmp_path):
        p = tmp_path / 'no_tasks.json'
        p.write_text(json.dumps({'status': 'FAILED'}), encoding='utf-8')
        with pytest.raises(KeyError):
            load_benchmark_results(str(p))


class TestExtractTaskRecord:
    """Tests for extract_task_record."""

    def test_returns_dict_with_seven_measurement_keys(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'total_tokens': 500}
        result = extract_task_record(entry)
        assert isinstance(result, dict)
        expected_keys = {'task_id', 'domain', 'total_tokens', 'replan_cycles', 'tests_passed', 'tests_total', 'completed'}
        assert set(result.keys()) == expected_keys
        assert 'variant' not in result

    def test_task_id_and_domain_extracted(self):
        entry = {'task_id': 'abc', 'domain': 'RL'}
        result = extract_task_record(entry)
        assert result['task_id'] == 'abc'
        assert result['domain'] == 'RL'

    def test_total_tokens_from_total_tokens_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'total_tokens': 42}
        result = extract_task_record(entry)
        assert result['total_tokens'] == 42.0
        assert isinstance(result['total_tokens'], (int, float))

    def test_total_tokens_from_tokens_used_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'tokens_used': 99.0}
        result = extract_task_record(entry)
        assert result['total_tokens'] == 99.0

    def test_total_tokens_defaults_to_zero(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['total_tokens'] == 0.0

    def test_replan_cycles_extracted(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'replan_cycles': 3}
        result = extract_task_record(entry)
        assert result['replan_cycles'] == 3
        assert isinstance(result['replan_cycles'], int)

    def test_replan_cycles_from_alternative_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'replans': 5}
        result = extract_task_record(entry)
        assert result['replan_cycles'] == 5

    def test_replan_cycles_defaults_to_zero(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['replan_cycles'] == 0

    def test_tests_passed_extracted(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'tests_passed': 10}
        result = extract_task_record(entry)
        assert result['tests_passed'] == 10

    def test_tests_passed_from_alternative_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'passed_tests': 7}
        result = extract_task_record(entry)
        assert result['tests_passed'] == 7

    def test_tests_passed_defaults_to_zero(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['tests_passed'] == 0

    def test_tests_total_extracted(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'tests_total': 15}
        result = extract_task_record(entry)
        assert result['tests_total'] == 15

    def test_tests_total_from_alternative_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'total_tests': 20}
        result = extract_task_record(entry)
        assert result['tests_total'] == 20

    def test_tests_total_defaults_to_zero(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['tests_total'] == 0

    def test_completed_true_from_status(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'completed': STATUS_COMPLETED}
        result = extract_task_record(entry)
        assert result['completed'] is True

    def test_completed_true_from_boolean_field(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'completed': True}
        result = extract_task_record(entry)
        assert result['completed'] is True

    def test_completed_false_when_status_failed(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'status': 'FAILED'}
        result = extract_task_record(entry)
        assert result['completed'] is False

    def test_completed_defaults_to_false(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['completed'] is False

    def test_missing_task_id_raises_key_error(self):
        entry = {'domain': 'ML'}
        with pytest.raises(KeyError):
            extract_task_record(entry)

    def test_missing_domain_raises_key_error(self):
        entry = {'task_id': 't1'}
        with pytest.raises(KeyError):
            extract_task_record(entry)

    def test_no_exception_on_empty_optional_fields(self):
        entry = {'task_id': 't1', 'domain': 'ML'}
        result = extract_task_record(entry)
        assert result['total_tokens'] == 0.0
        assert result['replan_cycles'] == 0
        assert result['tests_passed'] == 0
        assert result['tests_total'] == 0
        assert result['completed'] is False

    def test_value_types_correct(self):
        entry = {'task_id': 'x', 'domain': 'Y', 'total_tokens': 10.0, 'replan_cycles': 2, 'tests_passed': 3, 'tests_total': 4, 'completed': True}
        result = extract_task_record(entry)
        assert isinstance(result['task_id'], str)
        assert isinstance(result['domain'], str)
        assert isinstance(result['total_tokens'], (int, float))
        assert isinstance(result['replan_cycles'], int)
        assert isinstance(result['tests_passed'], int)
        assert isinstance(result['tests_total'], int)
        assert isinstance(result['completed'], bool)

    def test_no_variant_key_in_output(self):
        entry = {'task_id': 'v1', 'domain': 'CV', 'total_tokens': 100, 'replan_cycles': 1, 'tests_passed': 5, 'tests_total': 10, 'completed': True}
        result = extract_task_record(entry)
        assert VARIANT_FIELD_KEY not in result

    def test_completed_case_insensitive(self):
        entry = {'task_id': 't1', 'domain': 'ML', 'completed': 'completed'}
        result = extract_task_record(entry)
        assert result['completed'] is True


class TestAssignVariant:
    """Tests for assign_variant."""

    def test_adds_variant_key_to_every_record(self):
        records = [
            {'task_id': 't1', 'domain': 'ML', 'total_tokens': 100.0, 'replan_cycles': 0, 'tests_passed': 0, 'tests_total': 0, 'completed': False},
            {'task_id': 't2', 'domain': 'NLP', 'total_tokens': 200.0, 'replan_cycles': 1, 'tests_passed': 5, 'tests_total': 10, 'completed': True},
        ]
        result = assign_variant(records, VARIANT_FULL_HARNESS)
        assert len(result) == 2
        assert result[0][VARIANT_FIELD_KEY] == VARIANT_FULL_HARNESS
        assert result[1][VARIANT_FIELD_KEY] == VARIANT_FULL_HARNESS

    def test_does_not_mutate_original_records(self):
        records = [
            {'task_id': 't1', 'domain': 'ML', 'total_tokens': 50.0, 'replan_cycles': 0, 'tests_passed': 0, 'tests_total': 0, 'completed': False},
        ]
        result = assign_variant(records, VARIANT_WITHOUT_HYPERGRAPH)
        assert VARIANT_FIELD_KEY not in records[0]
        assert result[0][VARIANT_FIELD_KEY] == VARIANT_WITHOUT_HYPERGRAPH
        assert result is not records
        assert result[0] is not records[0]

    def test_empty_list_returns_empty_list(self):
        result = assign_variant([], VARIANT_FULL_HARNESS)
        assert result == []
        assert isinstance(result, list)

    def test_without_hypergraph_variant_string(self):
        records = [
            {'task_id': 't1', 'domain': 'RL', 'total_tokens': 75.0, 'replan_cycles': 2, 'tests_passed': 3, 'tests_total': 4, 'completed': True},
        ]
        result = assign_variant(records, VARIANT_WITHOUT_HYPERGRAPH)
        assert result[0][VARIANT_FIELD_KEY] == VARIANT_WITHOUT_HYPERGRAPH

    def test_preserves_all_measurement_fields(self):
        records = [
            {'task_id': 't9', 'domain': 'CV', 'total_tokens': 300.0, 'replan_cycles': 5, 'tests_passed': 8, 'tests_total': 12, 'completed': True},
        ]
        result = assign_variant(records, VARIANT_FULL_HARNESS)
        assert result[0]['task_id'] == 't9'
        assert result[0]['domain'] == 'CV'
        assert result[0]['total_tokens'] == 300.0
        assert result[0]['replan_cycles'] == 5
        assert result[0]['tests_passed'] == 8
        assert result[0]['tests_total'] == 12
        assert result[0]['completed'] is True
