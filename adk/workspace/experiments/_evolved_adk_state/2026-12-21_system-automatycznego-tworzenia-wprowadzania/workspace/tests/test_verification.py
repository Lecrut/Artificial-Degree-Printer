import pytest
from unittest.mock import patch, MagicMock
from verification import run_unit_tests, check_code_quality, check_doc_consistency, verify_pipeline_output, MIN_DOCSTRING_COVERAGE, MAX_LINE_LENGTH, MIN_COMPLEXITY_SCORE
from parameters import PASS_RATE_THRESHOLD

class TestRunUnitTests:

    def test_returns_correct_keys(self):
        result = run_unit_tests('x = 1\n', 'def test_x():\n    assert True\n')
        assert isinstance(result, dict)
        for key in ('passed', 'test_count', 'failures', 'pass_rate', 'errors'):
            assert key in result

    def test_empty_code_returns_failure(self):
        result = run_unit_tests('', 'def test_x():\n    assert True\n')
        assert result['passed'] is False
        assert result['test_count'] == 0
        assert result['pass_rate'] == 0.0
        assert len(result['errors']) > 0

    def test_empty_test_code_returns_failure(self):
        result = run_unit_tests('x = 1\n', '')
        assert result['passed'] is False
        assert result['test_count'] == 0
        assert result['pass_rate'] == 0.0
        assert len(result['errors']) > 0

    def test_both_empty_returns_failure(self):
        result = run_unit_tests('', '')
        assert result['passed'] is False
        assert result['test_count'] == 0
        assert result['pass_rate'] == 0.0
        assert len(result['errors']) > 0

    def test_all_passing_tests_self_contained(self):
        code = 'def add(a, b):\n    return a + b\n'
        test_code = 'def add(a, b):\n    return a + b\n\ndef test_add_positive():\n    assert add(1, 2) == 3\n\ndef test_add_zero():\n    assert add(0, 0) == 0\n'
        result = run_unit_tests(code, test_code)
        assert result['passed'] is True
        assert result['pass_rate'] == 1.0
        assert result['test_count'] >= 1
        assert result['failures'] == []

    def test_failing_test_detected_self_contained(self):
        code = 'def add(a, b):\n    return a + b\n'
        test_code = 'def test_fail():\n    assert 1 == 2\n'
        result = run_unit_tests(code, test_code)
        assert result['passed'] is False
        assert result['pass_rate'] == 0.0
        assert result['test_count'] >= 1
        assert len(result['failures']) > 0

    def test_pass_rate_between_zero_and_one(self):
        code = 'def add(a, b):\n    return a + b\n'
        test_code = 'def test_ok():\n    assert True\n\ndef test_bad():\n    assert False\n'
        result = run_unit_tests(code, test_code)
        assert 0.0 <= result['pass_rate'] <= 1.0

    def test_deterministic_results(self):
        code = 'x = 42\n'
        test_code = 'def test_x():\n    assert True\n'
        r1 = run_unit_tests(code, test_code)
        r2 = run_unit_tests(code, test_code)
        assert r1['passed'] == r2['passed']
        assert r1['test_count'] == r2['test_count']
        assert r1['pass_rate'] == r2['pass_rate']

    def test_failure_entries_have_name_and_message(self):
        code = 'def add(a, b):\n    return a + b\n'
        test_code = 'def test_will_fail():\n    assert 1 == 99\n'
        result = run_unit_tests(code, test_code)
        assert len(result['failures']) > 0
        for failure in result['failures']:
            assert 'name' in failure
            assert 'message' in failure
            assert isinstance(failure['name'], str)
            assert isinstance(failure['message'], str)

    def test_mixed_pass_and_fail_pass_rate(self):
        code = 'x = 1\n'
        test_code = 'def test_pass():\n    assert True\n\ndef test_fail():\n    assert False\n'
        result = run_unit_tests(code, test_code)
        assert result['passed'] is False
        assert 0.0 < result['pass_rate'] < 1.0
        assert result['test_count'] >= 2

    def test_import_error_reported(self):
        code = 'x = 1\n'
        test_code = 'def test_missing():\n    import totally_nonexistent_module_xyz\n'
        result = run_unit_tests(code, test_code)
        assert result['passed'] is False
        assert isinstance(result['errors'], list)

class TestCheckCodeQuality:

    def test_returns_correct_keys(self):
        code = 'def foo():\n    pass\n'
        result = check_code_quality(code)
        assert isinstance(result, dict)
        for key in ('score', 'has_docstrings', 'line_length_ok', 'complexity_ok', 'issues'):
            assert key in result

    def test_empty_code_zero_score(self):
        result = check_code_quality('')
        assert result['score'] == 0.0
        assert len(result['issues']) > 0
        assert any(('empty code' in issue.lower() for issue in result['issues']))

    def test_good_code_score_above_zero(self):
        code = '"""Module docstring."""\ndef greet(name: str) -> str:\n    """Return greeting."""\n    return f"Hello, {name}"\n'
        result = check_code_quality(code)
        assert result['score'] > 0.0
        assert 0.0 <= result['score'] <= 1.0

    def test_missing_docstrings_detected(self):
        code = '"""Module docstring."""\ndef no_doc():\n    return 42\n'
        result = check_code_quality(code)
        assert result['has_docstrings'] is False

    def test_line_length_violation_detected(self):
        long_line = 'x = ' + ' + '.join(['1'] * 80) + '\n'
        assert len(long_line.rstrip()) > MAX_LINE_LENGTH
        code = long_line
        result = check_code_quality(code)
        assert result['line_length_ok'] is False

    def test_score_in_valid_range(self):
        code = 'def f():\n    pass\n'
        result = check_code_quality(code)
        assert 0.0 <= result['score'] <= 1.0

    def test_issues_are_strings(self):
        code = 'def f():\n    pass\n'
        result = check_code_quality(code)
        assert isinstance(result['issues'], list)
        for issue in result['issues']:
            assert isinstance(issue, str)

    def test_class_without_docstring(self):
        code = '"""Module."""\nclass Foo:\n    pass\n'
        result = check_code_quality(code)
        assert result['has_docstrings'] is False

    def test_well_documented_code_has_docstrings_true(self):
        code = '"""Module docstring."""\ndef documented(x: int) -> int:\n    """A documented function."""\n    return x * 2\n'
        result = check_code_quality(code)
        assert result['has_docstrings'] is True

    def test_well_documented_code_score_positive(self):
        code = '"""Module docstring."""\ndef documented(x: int) -> int:\n    """A documented function."""\n    return x * 2\n'
        result = check_code_quality(code)
        assert result['score'] > 0.0
        assert result['has_docstrings'] is True

class TestCheckDocConsistency:

    def test_returns_correct_keys(self):
        result = check_doc_consistency('The function process_data works well.', 'def process_data(x):\n    """Process data."""\n    return x\n')
        assert isinstance(result, dict)
        for key in ('consistent', 'score', 'missing_in_code', 'missing_in_doc'):
            assert key in result

    def test_empty_doc_yields_inconsistency(self):
        code = 'def foo():\n    """Foo."""\n    return 1\n'
        result = check_doc_consistency('', code)
        assert result['consistent'] is False
        assert result['score'] == 0.0

    def test_empty_code_yields_inconsistency(self):
        doc = 'The function bar does things.'
        result = check_doc_consistency(doc, '')
        assert result['consistent'] is False
        assert result['score'] == 0.0

    def test_both_empty_yields_inconsistency(self):
        result = check_doc_consistency('', '')
        assert result['consistent'] is False
        assert result['score'] == 0.0
        assert result['missing_in_code'] == []
        assert result['missing_in_doc'] == []

    def test_consistent_doc_and_code(self):
        doc = 'The module provides compute_area function to calculate the area of a rectangle.\n'
        code = '"""Area computation module."""\ndef compute_area(w: float, h: float) -> float:\n    """Calculate area of a rectangle."""\n    return w * h\n'
        result = check_doc_consistency(doc, code)
        assert result['score'] > 0.0
        assert 'compute_area' not in result['missing_in_code']

    def test_missing_in_code_populated(self):
        doc = 'The function alpha and beta handle processing.'
        code = 'def gamma():\n    """Gamma."""\n    pass\n'
        result = check_doc_consistency(doc, code)
        assert isinstance(result['missing_in_code'], list)
        assert 'alpha' in result['missing_in_code']
        assert 'beta' in result['missing_in_code']

    def test_missing_in_doc_populated(self):
        doc = 'This module describes something generic.'
        code = '"""Module."""\ndef specific_function():\n    """Specific."""\n    pass\n'
        result = check_doc_consistency(doc, code)
        assert 'specific_function' in result['missing_in_doc']

    def test_score_in_valid_range(self):
        doc = 'Some documentation about alpha.'
        code = 'def alpha():\n    """Alpha."""\n    pass\n'
        result = check_doc_consistency(doc, code)
        assert 0.0 <= result['score'] <= 1.0

    def test_consistent_all_doc_terms_in_code(self):
        doc = 'The function alpha and function beta perform tasks.'
        code = 'def alpha():\n    """Alpha."""\n    pass\ndef beta():\n    """Beta."""\n    pass\n'
        result = check_doc_consistency(doc, code)
        assert 'alpha' not in result['missing_in_code']
        assert 'beta' not in result['missing_in_code']

class TestVerifyPipelineOutput:

    def test_returns_correct_keys(self):
        output = {'code': 'def f():\n    """F."""\n    pass\n', 'test_code': 'def test_f():\n    assert True\n', 'doc': 'Module f description.', 'figures': []}
        result = verify_pipeline_output(output)
        assert isinstance(result, dict)
        for key in ('passed', 'verification_pass_rate', 'checks_executed', 'details', 'failure_reasons'):
            assert key in result

    def test_empty_output(self):
        result = verify_pipeline_output({})
        assert result['passed'] is False
        assert result['verification_pass_rate'] == 0.0
        assert result['checks_executed'] == []
        assert len(result['failure_reasons']) > 0
        assert any(('no verifiable content' in r.lower() for r in result['failure_reasons']))

    def test_code_only_triggers_code_check(self):
        output = {'code': 'def f():\n    """F."""\n    pass\n'}
        result = verify_pipeline_output(output)
        assert 'check_code_quality' in result['checks_executed']
        assert 'check_code_quality' in result['details']

    def test_doc_only_triggers_doc_check(self):
        output = {'doc': 'Some documentation here.', 'code': 'def f():\n    """F."""\n    pass\n'}
        result = verify_pipeline_output(output)
        assert len(result['checks_executed']) >= 1

    def test_pass_rate_in_valid_range(self):
        output = {'code': 'x = 1\n'}
        result = verify_pipeline_output(output)
        assert 0.0 <= result['verification_pass_rate'] <= 1.0

    def test_checks_executed_are_strings(self):
        output = {'code': 'def f():\n    """F."""\n    pass\n'}
        result = verify_pipeline_output(output)
        assert isinstance(result['checks_executed'], list)
        for chk in result['checks_executed']:
            assert isinstance(chk, str)

    def test_failure_reasons_are_strings(self):
        output = {}
        result = verify_pipeline_output(output)
        assert isinstance(result['failure_reasons'], list)
        for r in result['failure_reasons']:
            assert isinstance(r, str)

    def test_details_maps_to_dicts(self):
        output = {'code': 'def f():\n    """F."""\n    pass\n'}
        result = verify_pipeline_output(output)
        for name, detail in result['details'].items():
            assert isinstance(name, str)
            assert isinstance(detail, dict)

    def test_good_code_can_pass(self):
        good_code = '"""A well-documented module."""\ndef compute(x: int) -> int:\n    """Double the input."""\n    return x * 2\n'
        output = {'code': good_code}
        result = verify_pipeline_output(output)
        assert result['verification_pass_rate'] > 0.0

    def test_figures_key_triggers_figure_check(self):
        fig = {'path': 'fig.png', 'description': 'A plot'}
        output = {'figures': [fig]}
        result = verify_pipeline_output(output)
        assert len(result['checks_executed']) > 0

    def test_test_code_triggers_unit_test_check(self):
        code = 'def add(a, b):\n    return a + b\n'
        test_code = 'def test_add():\n    assert add(1, 2) == 3\n'
        output = {'code': code, 'test_code': test_code}
        result = verify_pipeline_output(output)
        assert 'run_unit_tests' in result['checks_executed']
        assert 'run_unit_tests' in result['details']

    def test_good_code_and_tests_high_pass_rate(self):
        good_code = '"""A well-documented module."""\ndef compute(x: int) -> int:\n    """Double the input."""\n    return x * 2\n'
        test_code = 'def compute(x: int) -> int:\n    """Double."""\n    return x * 2\n\ndef test_compute():\n    assert compute(2) == 4\n\ndef test_compute_zero():\n    assert compute(0) == 0\n'
        output = {'code': good_code, 'test_code': test_code}
        result = verify_pipeline_output(output)
        assert result['verification_pass_rate'] >= PASS_RATE_THRESHOLD
