import numpy as np
import pytest
from evaluator import compute_metrics


def test_compute_metrics_returns_dict_with_exactly_four_keys():
    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_scores = np.array([0.1, 0.2, 0.8, 0.7, 0.3, 0.9])
    result = compute_metrics(y_true, y_scores)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'f1', 'auc_pr', 'precision', 'recall'}


def test_compute_metrics_values_are_floats():
    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_scores = np.array([0.1, 0.2, 0.8, 0.7, 0.3, 0.9])
    result = compute_metrics(y_true, y_scores)
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert isinstance(result[key], float)


def test_compute_metrics_perfect_scores():
    """When anomalies have strictly higher scores than normals, AUC-PR should be 1.0."""
    y_true = np.array([0, 0, 0, 1, 1, 1])
    y_scores = np.array([0.1, 0.2, 0.3, 0.7, 0.8, 0.9])
    result = compute_metrics(y_true, y_scores)
    assert result['auc_pr'] == pytest.approx(1.0)
    assert result['f1'] == pytest.approx(1.0)
    assert result['precision'] == pytest.approx(1.0)
    assert result['recall'] == pytest.approx(1.0)


def test_compute_metrics_inverted_scores():
    """When anomalies have lower scores than normals (wrong direction), metrics should be poor.
    This test detects an implementation that does nothing or returns constant values."""
    y_true = np.array([0, 0, 0, 1, 1, 1])
    y_scores = np.array([0.7, 0.8, 0.9, 0.1, 0.2, 0.3])
    result = compute_metrics(y_true, y_scores)
    # The optimal threshold should yield low or zero F1 since ranking is inverted
    assert result['auc_pr'] < 1.0
    assert result['f1'] < 1.0


def test_compute_metrics_metrics_are_consistent():
    """F1 must equal 2*precision*recall/(precision+recall) at the optimal threshold."""
    rng = np.random.default_rng(42)
    y_true = np.array([0, 0, 1, 1, 0, 1, 0, 1, 0, 0])
    y_scores = rng.random(10)
    result = compute_metrics(y_true, y_scores)
    if result['precision'] + result['recall'] > 0:
        expected_f1 = 2 * result['precision'] * result['recall'] / (result['precision'] + result['recall'])
        assert result['f1'] == pytest.approx(expected_f1, rel=1e-5)
    else:
        assert result['f1'] == 0.0


def test_compute_metrics_ranges():
    """All metric values must be in [0, 1]."""
    rng = np.random.default_rng(123)
    y_true = np.array([0, 1, 0, 1, 1, 0, 1, 0])
    y_scores = rng.random(8)
    result = compute_metrics(y_true, y_scores)
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert 0.0 <= result[key] <= 1.0, f"{key}={result[key]} out of [0, 1]"


def test_compute_metrics_does_not_modify_inputs():
    """Function must not modify the input arrays."""
    y_true = np.array([0, 0, 1, 1, 0, 1])
    y_scores = np.array([0.1, 0.2, 0.8, 0.7, 0.3, 0.9])
    y_true_copy = y_true.copy()
    y_scores_copy = y_scores.copy()
    compute_metrics(y_true, y_scores)
    np.testing.assert_array_equal(y_true, y_true_copy)
    np.testing.assert_array_equal(y_scores, y_scores_copy)


def test_compute_metrics_deterministic():
    """Same inputs must produce same outputs on repeated calls."""
    rng = np.random.default_rng(7)
    y_true = np.array([0, 1, 0, 1, 1, 0, 0, 1])
    y_scores = rng.random(8)
    r1 = compute_metrics(y_true, y_scores)
    r2 = compute_metrics(y_true, y_scores)
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert r1[key] == r2[key]


def test_compute_metrics_empty_arrays():
    """When both arrays are empty, all metric values should be 0.0."""
    y_true = np.array([], dtype=int)
    y_scores = np.array([], dtype=float)
    result = compute_metrics(y_true, y_scores)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'f1', 'auc_pr', 'precision', 'recall'}
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert result[key] == 0.0


def test_compute_metrics_all_anomalies():
    """When y_true is all ones, metrics should still be computed (edge case from docstring)."""
    y_true = np.array([1, 1, 1, 1])
    y_scores = np.array([0.5, 0.6, 0.7, 0.8])
    result = compute_metrics(y_true, y_scores)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'f1', 'auc_pr', 'precision', 'recall'}
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert 0.0 <= result[key] <= 1.0


def test_compute_metrics_all_normals():
    """When y_true is all zeros, metrics should still be computed (edge case from docstring)."""
    y_true = np.array([0, 0, 0, 0])
    y_scores = np.array([0.1, 0.2, 0.3, 0.4])
    result = compute_metrics(y_true, y_scores)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'f1', 'auc_pr', 'precision', 'recall'}
    for key in ('f1', 'auc_pr', 'precision', 'recall'):
        assert 0.0 <= result[key] <= 1.0
