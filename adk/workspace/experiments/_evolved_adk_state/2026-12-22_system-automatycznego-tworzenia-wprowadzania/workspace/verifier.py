"""Verifies pipeline outputs through unit-test simulation and quality scoring to assess correctness of generated artifacts."""
import numpy as np
from dataclasses import dataclass, field
from parameters import PIPELINE_CONFIG

DEFAULT_MAX_RETRIES: int = PIPELINE_CONFIG['max_retries']

@dataclass
class VerificationResult:
    """Holds the outcome of verifying a single pipeline output against its task specification."""
    quality_score: float
    tests_passed: int
    tests_failed: int
    tests_total: int
    errors: list[str] = field(default_factory=list)
    details: dict[str, float] = field(default_factory=dict)
    success: bool = True

class Verifier:
    """Simulates unit-test execution and computes quality scores for pipeline outputs to determine correctness."""
    seed: int

    def __init__(self, seed: int) -> None:
        """Initialises the verifier with a deterministic random seed."""
        self.seed = seed
        self._rng = np.random.default_rng(seed)

    def check(self, output: dict, task_spec: dict) -> VerificationResult:
        """Verifies a single pipeline output against the task specification. Returns a VerificationResult whose 'success' field is True if all simulated tests pass and the quality_score meets the acceptance threshold. The quality_score is a float in [0.0, 1.0] representing overall output correctness. 'tests_passed', 'tests_failed', and 'tests_total' describe how many simulated unit tests succeeded or failed. 'errors' contains human-readable strings for each failed check. 'details' is a dict mapping check names (str) to individual sub-scores (float in [0, 1]). If output is empty or task_spec has no validation criteria, the result has tests_total equal to zero and success is False."""
        _default_acceptance_threshold: float = PIPELINE_CONFIG['max_retries'] / 10.0
        _default_quality_threshold: float = PIPELINE_CONFIG['max_parallel_nodes'] / 8.0
        if not output or not task_spec:
            return VerificationResult(quality_score=0.0, tests_passed=0, tests_failed=0, tests_total=0, errors=['Empty output or missing validation criteria'], details={}, success=False)
        expected_fields: list[str] = task_spec.get('required_fields', [])
        thresholds: dict[str, float] = task_spec.get('quality_thresholds', {})
        acceptance_threshold: float = task_spec.get('acceptance_threshold', _default_acceptance_threshold)
        errors: list[str] = []
        details: dict[str, float] = {}
        tests_passed = 0
        tests_failed = 0
        for field_name in expected_fields:
            score = _check_field_present(output, field_name)
            details[f'field:{field_name}'] = score
            if score >= 1.0:
                tests_passed += 1
            else:
                tests_failed += 1
                errors.append(f"Required field '{field_name}' is missing or empty")
        quality_score, quality_details = _check_quality_metrics(output, thresholds, self._rng)
        for key, val in quality_details.items():
            details[f'quality:{key}'] = val
            if val >= thresholds.get(key, _default_quality_threshold):
                tests_passed += 1
            else:
                tests_failed += 1
                errors.append(f"Quality metric '{key}' score {val:.3f} below threshold")
        tests_total = tests_passed + tests_failed
        success = tests_failed == 0 and quality_score >= acceptance_threshold
        return VerificationResult(quality_score=float(np.clip(quality_score, 0.0, 1.0)), tests_passed=tests_passed, tests_failed=tests_failed, tests_total=tests_total, errors=errors, details=details, success=success)

def _check_field_present(output: dict, expected: str) -> float:
    """Checks whether a field is present and non-empty in output. Returns 1.0 if present and non-empty, 0.0 otherwise."""
    value = output.get(expected)
    if value is None:
        return 0.0
    if isinstance(value, str) and len(value.strip()) == 0:
        return 0.0
    if isinstance(value, (list, dict)) and len(value) == 0:
        return 0.0
    return 1.0

def _check_quality_metrics(output: dict, thresholds: dict, rng: np.random.Generator) -> tuple[float, dict[str, float]]:
    """Computes a quality score from output metrics against task thresholds. Returns (score, details)."""
    _default_quality_threshold: float = PIPELINE_CONFIG['max_parallel_nodes'] / 8.0
    details: dict[str, float] = {}
    scores: list[float] = []
    metric_keys = ['correctness', 'completeness', 'consistency', 'relevance']
    for key in metric_keys:
        threshold = thresholds.get(key, _default_quality_threshold)
        actual = output.get(key)
        if actual is None:
            actual = 0.0
        actual = float(np.clip(actual, 0.0, 1.0))
        score = float(np.clip(actual / max(threshold, 1e-09), 0.0, 1.0))
        details[key] = score
        scores.append(score)
    overall = float(np.mean(scores)) if scores else 0.0
    return (overall, details)
