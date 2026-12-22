import pytest
import numpy as np
from unittest.mock import MagicMock, patch
from baseline import BaselineResult, BaselinePipeline
from task_generator import TaskSpec, generate_tasks
from verifier import VerificationResult


class TestBaselineResult:

    def test_default_values(self) -> None:
        r = BaselineResult()
        assert r.successes == 0
        assert r.failures == 0
        assert r.error_recoveries == 0
        assert r.error_occurrences == 0
        assert r.total_quality_score == 0.0
        assert r.verification_success_rate == 0.0
        assert r.error_recovery_rate == 0.0
        assert r.verification_results == []

    def test_custom_values(self) -> None:
        vr = VerificationResult(
            quality_score=85.0, tests_passed=3, tests_failed=1,
            tests_total=4, errors=[], details={"ok": True}, success=True
        )
        r = BaselineResult(
            successes=5, failures=2, error_recoveries=1,
            error_occurrences=3, total_quality_score=425.0,
            verification_success_rate=5.0 / 7.0, error_recovery_rate=1.0 / 3.0,
            verification_results=[vr],
        )
        assert r.successes == 5
        assert r.failures == 2
        assert r.error_recoveries == 1
        assert r.error_occurrences == 3
        assert np.isclose(r.total_quality_score, 425.0)
        assert np.isclose(r.verification_success_rate, 5.0 / 7.0)
        assert np.isclose(r.error_recovery_rate, 1.0 / 3.0)
        assert len(r.verification_results) == 1


class TestBaselinePipeline:

    def test_init_stores_seed(self) -> None:
        p = BaselinePipeline(seed=42)
        assert isinstance(p.max_retries, int)

    def test_empty_task_list(self) -> None:
        p = BaselinePipeline(seed=42)
        result = p.run([])
        assert isinstance(result, BaselineResult)
        assert result.successes == 0
        assert result.failures == 0
        assert result.error_recoveries == 0
        assert result.error_occurrences == 0
        assert result.total_quality_score == 0.0
        assert result.verification_success_rate == 0.0
        assert result.error_recovery_rate == 0.0
        assert result.verification_results == []

    def test_run_returns_baseline_result(self) -> None:
        tasks = generate_tasks(n=2, complexity=1, seed=42)
        p = BaselinePipeline(seed=42)
        result = p.run(tasks)
        assert isinstance(result, BaselineResult)
        assert len(result.verification_results) == 2

    def test_determinism(self) -> None:
        tasks = generate_tasks(n=5, complexity=2, seed=42)
        r1 = BaselinePipeline(seed=123).run(tasks)
        r2 = BaselinePipeline(seed=123).run(tasks)
        assert r1.successes == r2.successes
        assert r1.failures == r2.failures
        assert r1.error_recoveries == r2.error_recoveries
        assert r1.error_occurrences == r2.error_occurrences
        assert np.isclose(r1.total_quality_score, r2.total_quality_score)
        assert np.isclose(r1.verification_success_rate, r2.verification_success_rate)
        assert np.isclose(r1.error_recovery_rate, r2.error_recovery_rate)

    def test_counters_sum(self) -> None:
        tasks = generate_tasks(n=10, complexity=2, seed=42)
        p = BaselinePipeline(seed=42)
        result = p.run(tasks)
        assert result.successes + result.failures == len(tasks)

    def test_rates_in_range(self) -> None:
        tasks = generate_tasks(n=10, complexity=2, seed=42)
        p = BaselinePipeline(seed=42)
        result = p.run(tasks)
        assert 0.0 <= result.verification_success_rate <= 1.0
        assert 0.0 <= result.error_recovery_rate <= 1.0

    def test_quality_score_non_negative(self) -> None:
        tasks = generate_tasks(n=5, complexity=2, seed=42)
        p = BaselinePipeline(seed=42)
        result = p.run(tasks)
        assert result.total_quality_score >= 0.0

    def test_zero_failure_probability_yields_success(self) -> None:
        ok_vr = VerificationResult(
            quality_score=90.0, tests_passed=4, tests_failed=0,
            tests_total=4, errors=[], details={}, success=True
        )
        tasks = [
            TaskSpec(
                task_id=f"t{i}", category="code",
                description=f"Task {i}", dependencies=[],
                expected_duration_s=1.0, failure_probability=0.0,
            )
            for i in range(3)
        ]
        mock_verifier = MagicMock()
        mock_verifier.check.return_value = ok_vr
        p = BaselinePipeline(seed=42)
        with patch("baseline.Verifier", return_value=mock_verifier):
            result = p.run(tasks)
        assert result.successes == 3
        assert result.failures == 0
        assert result.error_occurrences == 0
        assert np.isclose(result.verification_success_rate, 1.0)

    def test_retry_recovery(self) -> None:
        task = TaskSpec(
            task_id="t0", category="code",
            description="Test recovery", dependencies=[],
            expected_duration_s=1.0, failure_probability=1.0,
        )
        fail_vr = VerificationResult(
            quality_score=30.0, tests_passed=1, tests_failed=3,
            tests_total=4, errors=["fail"], details={}, success=False
        )
        ok_vr = VerificationResult(
            quality_score=90.0, tests_passed=4, tests_failed=0,
            tests_total=4, errors=[], details={}, success=True
        )
        mock_verifier = MagicMock()
        mock_verifier.check.side_effect = [fail_vr, ok_vr]
        p = BaselinePipeline(seed=42)
        with patch("baseline.Verifier", return_value=mock_verifier), \
             patch("random.random", return_value=0.5):
            result = p.run([task])
        assert result.successes == 1
        assert result.error_recoveries == 1
        assert result.error_occurrences == 1
        assert np.isclose(result.total_quality_score, 90.0)
        assert np.isclose(result.verification_success_rate, 1.0)

    def test_permanent_failure(self) -> None:
        task = TaskSpec(
            task_id="t0", category="code",
            description="Always fails", dependencies=[],
            expected_duration_s=1.0, failure_probability=1.0,
        )
        fail_vr = VerificationResult(
            quality_score=10.0, tests_passed=0, tests_failed=4,
            tests_total=4, errors=["fail"], details={}, success=False
        )
        mock_verifier = MagicMock()
        mock_verifier.check.return_value = fail_vr
        p = BaselinePipeline(seed=42)
        with patch("baseline.Verifier", return_value=mock_verifier), \
             patch("random.random", return_value=0.5):
            result = p.run([task])
        assert result.successes == 0
        assert result.failures == 1
        assert result.error_occurrences >= 1
        assert np.isclose(result.verification_success_rate, 0.0)
