import pytest
import numpy as np
from verifier import DEFAULT_MAX_RETRIES, VerificationResult, Verifier

def test_default_max_retries_type_and_value():
    """DEFAULT_MAX_RETRIES is an int and has a positive value."""
    assert isinstance(DEFAULT_MAX_RETRIES, int)
    assert DEFAULT_MAX_RETRIES > 0

def test_verification_result_is_dataclass():
    """VerificationResult is a dataclass with all declared attributes."""
    assert hasattr(VerificationResult, '__dataclass_fields__')
    fields = VerificationResult.__dataclass_fields__
    for attr in ('quality_score', 'tests_passed', 'tests_failed', 'tests_total', 'errors', 'details', 'success'):
        assert attr in fields

def test_verification_result_construction_with_required_args():
    """Can construct VerificationResult with required fields and defaults apply."""
    vr = VerificationResult(quality_score=0.85, tests_passed=8, tests_failed=2, tests_total=10)
    assert isinstance(vr.quality_score, float)
    assert isinstance(vr.tests_passed, int)
    assert isinstance(vr.tests_failed, int)
    assert isinstance(vr.tests_total, int)
    assert isinstance(vr.errors, list)
    assert isinstance(vr.details, dict)
    assert isinstance(vr.success, bool)

def test_verification_result_default_errors_empty():
    """Default errors list is empty."""
    vr = VerificationResult(quality_score=0.0, tests_passed=0, tests_failed=0, tests_total=0)
    assert vr.errors == []

def test_verification_result_default_details_empty():
    """Default details dict is empty."""
    vr = VerificationResult(quality_score=0.0, tests_passed=0, tests_failed=0, tests_total=0)
    assert vr.details == {}

def test_verification_result_default_success_is_true():
    """Default success flag is True."""
    vr = VerificationResult(quality_score=0.5, tests_passed=5, tests_failed=0, tests_total=5)
    assert vr.success is True

def test_verification_result_can_override_all_fields():
    """All fields can be explicitly overridden during construction."""
    vr = VerificationResult(quality_score=0.3, tests_passed=2, tests_failed=8, tests_total=10, errors=['fail_a', 'fail_b'], details={'metric1': 0.3}, success=False)
    assert vr.quality_score == 0.3
    assert vr.tests_passed == 2
    assert vr.tests_failed == 8
    assert vr.tests_total == 10
    assert len(vr.errors) == 2
    assert vr.success is False
    assert vr.details == {'metric1': 0.3}

def test_verification_result_attribute_types():
    """Attributes retain their declared types after construction."""
    vr = VerificationResult(quality_score=0.7, tests_passed=7, tests_failed=1, tests_total=8, errors=['err1'], details={'q': 0.7}, success=True)
    assert isinstance(vr.quality_score, float)
    assert isinstance(vr.tests_passed, int)
    assert isinstance(vr.tests_failed, int)
    assert isinstance(vr.tests_total, int)
    assert isinstance(vr.errors, list)
    assert isinstance(vr.details, dict)
    assert isinstance(vr.success, bool)

def test_verifier_construction_with_seed():
    """Verifier can be constructed with a seed argument."""
    v = Verifier(seed=42)
    assert hasattr(v, 'seed')

def test_verifier_seed_stored_correctly():
    """The seed attribute stores the value passed to __init__."""
    v = Verifier(seed=123)
    assert v.seed == 123

def test_verifier_seed_is_int():
    """The seed attribute is an integer."""
    v = Verifier(seed=0)
    assert isinstance(v.seed, int)

def test_verifier_check_returns_verification_result():
    """Verifier.check returns a VerificationResult instance."""
    v = Verifier(seed=42)
    result = v.check(output={}, task_spec={})
    assert isinstance(result, VerificationResult)

def test_verifier_check_deterministic():
    """Calling check with the same inputs and seed yields identical results."""
    v = Verifier(seed=7)
    output = {'field_a': 'value1', 'field_b': 'value2'}
    task_spec = {'fields': ['field_a', 'field_b'], 'thresholds': {}}
    r1 = v.check(output, task_spec)
    r2 = v.check(output, task_spec)
    assert r1.quality_score == r2.quality_score
    assert r1.tests_passed == r2.tests_passed
    assert r1.tests_failed == r2.tests_failed
    assert r1.tests_total == r2.tests_total
    assert r1.success == r2.success
    assert r1.errors == r2.errors
    assert r1.details == r2.details

def test_verifier_check_with_complete_output():
    """Check with a complete output and matching task spec produces a valid result."""
    v = Verifier(seed=1)
    output = {'code': "print('hello')", 'tests': [{'name': 't1', 'passed': True}, {'name': 't2', 'passed': True}], 'quality': 0.95}
    task_spec = {'required_fields': ['code', 'tests'], 'thresholds': {'quality': 0.8}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert isinstance(result.quality_score, float)
    assert isinstance(result.tests_passed, int)
    assert isinstance(result.tests_failed, int)
    assert isinstance(result.tests_total, int)
    assert isinstance(result.errors, list)
    assert isinstance(result.details, dict)
    assert isinstance(result.success, bool)

def test_verifier_check_with_empty_output():
    """Check with an empty output does not crash and returns a valid result."""
    v = Verifier(seed=2)
    result = v.check(output={}, task_spec={})
    assert isinstance(result, VerificationResult)
    assert isinstance(result.quality_score, float)
    assert isinstance(result.errors, list)
    assert isinstance(result.details, dict)

def test_verifier_check_with_empty_task_spec():
    """Check with an empty task spec does not crash."""
    v = Verifier(seed=3)
    result = v.check(output={'a': 1}, task_spec={})
    assert isinstance(result, VerificationResult)
    assert isinstance(result.quality_score, float)

def test_verifier_check_with_nonempty_fields():
    """When required fields are present and non-empty, field checks pass."""
    v = Verifier(seed=10)
    output = {'result': 'good', 'code': 'x = 1'}
    task_spec = {'required_fields': ['result', 'code'], 'thresholds': {}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.tests_total >= 2
    assert result.tests_passed >= 2

def test_verifier_check_with_missing_fields():
    """When required fields are missing, failures are detected and success is False."""
    v = Verifier(seed=11)
    output = {'only_one': 'value'}
    task_spec = {'required_fields': ['only_one', 'missing_field', 'another_missing'], 'thresholds': {}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.tests_failed >= 2
    assert result.tests_passed >= 1
    assert result.tests_total > 3
    assert result.success is False

def test_verifier_check_with_empty_field_values():
    """Fields present but with empty values are treated as failures."""
    v = Verifier(seed=12)
    output = {'field_a': '', 'field_b': 'not empty'}
    task_spec = {'required_fields': ['field_a', 'field_b'], 'thresholds': {}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.tests_failed >= 1
    assert result.tests_passed >= 1

def test_verifier_check_with_quality_threshold_met():
    """Threshold check produces valid result with correct metric detail."""
    v = Verifier(seed=20)
    output = {'metric': 0.95}
    task_spec = {'thresholds': {'metric': 0.8}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert isinstance(result.quality_score, float)
    assert isinstance(result.details, dict)
    assert len(result.details) > 0
    assert any((k.startswith('quality:') for k in result.details))

def test_verifier_check_with_quality_threshold_not_met():
    """When quality is below threshold, the result reports failure."""
    v = Verifier(seed=21)
    output = {'metric': 0.1}
    task_spec = {'thresholds': {'metric': 0.9}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.success is False

def test_verifier_check_with_quality_threshold_exceeded():
    """Quality above threshold produces a higher score than quality at threshold."""
    v = Verifier(seed=22)
    output_above = {'metric': 1.0}
    output_at = {'metric': 0.7}
    task_spec = {'thresholds': {'metric': 0.7}}
    r_above = v.check(output_above, task_spec)
    r_at = v.check(output_at, task_spec)
    assert r_above.quality_score >= r_at.quality_score

def test_verifier_check_with_partial_thresholds_met():
    """Some thresholds met, some not, produces a mixed result."""
    v = Verifier(seed=23)
    output = {'a': 0.95, 'b': 0.1}
    task_spec = {'thresholds': {'a': 0.8, 'b': 0.8}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.success is False

def test_verifier_check_different_seeds_same_output():
    """Two verifiers with different seeds on the same deterministic input both return valid results."""
    v1 = Verifier(seed=100)
    v2 = Verifier(seed=200)
    output = {'x': 0.9}
    task_spec = {'thresholds': {'x': 0.5}}
    r1 = v1.check(output, task_spec)
    r2 = v2.check(output, task_spec)
    assert isinstance(r1, VerificationResult)
    assert isinstance(r2, VerificationResult)

def test_verifier_check_with_full_spec():
    """Check with both required_fields and thresholds works end-to-end."""
    v = Verifier(seed=42)
    output = {'code': 'def f(): return 42', 'docs': 'Documentation here', 'quality': 0.9}
    task_spec = {'required_fields': ['code', 'docs'], 'thresholds': {'quality': 0.7}}
    result = v.check(output, task_spec)
    assert isinstance(result, VerificationResult)
    assert result.tests_total >= 4
    assert isinstance(result.errors, list)
    assert isinstance(result.details, dict)
