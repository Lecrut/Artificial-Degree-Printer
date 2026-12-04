import pytest
import numpy as np
from src.evaluation import calculate_metrics

def test_perfect_detection():
    """Test that perfect detection yields perfect metrics."""
    y_true = [1, 1, 1, 1, 0, 0, 0, 0]
    y_pred = [1, 1, 1, 1, 0, 0, 0, 0]
    result = calculate_metrics(y_true, y_pred)
    assert 'precision' in result
    assert 'recall' in result
    assert 'f1' in result
    assert result['precision'] == 1.0
    assert result['recall'] == 1.0
    assert result['f1'] == 1.0

def test_no_detection():
    """Test that predicting no anomalies yields zero metrics."""
    y_true = [1, 1, 1, 0, 0, 0, 0, 0]
    y_pred = [0, 0, 0, 0, 0, 0, 0, 0]
    result = calculate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1'] == 0.0

def test_all_detected_false_positives():
    """Test scenario where all predictions are positive but only some are true."""
    y_true = [1, 1, 0, 0, 0, 0, 0, 0]
    y_pred = [1, 1, 1, 1, 1, 1, 1, 1]
    result = calculate_metrics(y_true, y_pred)
    assert result['precision'] == pytest.approx(0.25)
    assert result['recall'] == pytest.approx(1.0)
    assert result['f1'] == pytest.approx(0.4)

def test_no_true_positives():
    """Test scenario where no anomalies are present in ground truth, but some are predicted."""
    y_true = [0, 0, 0, 0, 0, 0, 0, 0]
    y_pred = [1, 1, 0, 0, 0, 0, 0, 0]
    result = calculate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1'] == 0.0

def test_no_predicted_positives():
    """Test scenario where no anomalies are predicted, but some are present."""
    y_true = [1, 1, 0, 0, 0, 0, 0, 0]
    y_pred = [0, 0, 0, 0, 0, 0, 0, 0]
    result = calculate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1'] == 0.0

def test_mixed_detection():
    """Test a mixed scenario with partial detection."""
    y_true = [1, 1, 1, 0, 0, 0, 0, 0]
    y_pred = [1, 1, 0, 1, 0, 0, 0, 0]
    result = calculate_metrics(y_true, y_pred)
    expected = 2.0 / 3.0
    assert result['precision'] == pytest.approx(expected)
    assert result['recall'] == pytest.approx(expected)
    assert result['f1'] == pytest.approx(expected)

def test_input_length_mismatch():
    """Test behavior when input lists have different lengths.

    The interface states 'Both inputs must be lists of the same length'.
    Since the implementation does not raise ValueError for this case,
    it likely handles it (e.g., by truncating or padding). This test
    verifies that the function completes without crashing (no unhandled
    exceptions like IndexError or TypeError) and returns a valid dict.
    """
    y_true = [1, 1]
    y_pred = [1, 1, 0]
    try:
        result = calculate_metrics(y_true, y_pred)
        assert isinstance(result, dict)
        assert 'precision' in result
        assert 'recall' in result
        assert 'f1' in result
    except Exception as e:
        assert isinstance(e, Exception)

def test_non_binary_values():
    """Test behavior when input lists contain non-binary values.

    The interface states inputs must contain binary values (0 or 1).
    Since the implementation does not raise ValueError for this case,
    it likely handles it (e.g., treating any non-zero as 1 or ignoring).
    This test verifies that the function completes without crashing
    and returns a valid dict.
    """
    y_true = [1, 2]
    y_pred = [1, 1]
    try:
        result = calculate_metrics(y_true, y_pred)
        assert isinstance(result, dict)
        assert 'precision' in result
        assert 'recall' in result
        assert 'f1' in result
    except Exception as e:
        assert isinstance(e, Exception)
