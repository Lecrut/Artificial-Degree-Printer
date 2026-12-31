import pytest
import numpy as np
from evaluation import evaluate


class TestEvaluateBasicMetrics:
    """Tests basic precision, recall, and F1 computation."""

    def test_perfect_detection(self):
        """When predictions exactly match ground truth (all anomalies found), all metrics are 1.0."""
        y_true = [1, 0, 1, 0, 1]
        y_pred = [1, 0, 1, 0, 1]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 1.0
        assert result['recall'] == 1.0
        assert result['f1'] == 1.0

    def test_all_normal_no_anomalies(self):
        """When there are no actual anomalies (all zeros in y_true), recall is 0.0."""
        y_true = [0, 0, 0, 0]
        y_pred = [0, 0, 0, 0]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0

    def test_all_anomalies_all_detected(self):
        """When all positions are anomalies and all are detected, metrics are 1.0."""
        y_true = [1, 1, 1, 1]
        y_pred = [1, 1, 1, 1]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 1.0
        assert result['recall'] == 1.0
        assert result['f1'] == 1.0

    def test_no_positive_predictions(self):
        """When no positive predictions are made (all zeros in y_pred) but anomalies exist, precision is 0.0."""
        y_true = [1, 0, 1, 0]
        y_pred = [0, 0, 0, 0]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0

    def test_no_actual_anomalies_but_positive_predictions(self):
        """When y_true is all zeros but y_pred has some ones, precision is 0.0, recall is 0.0."""
        y_true = [0, 0, 0, 0]
        y_pred = [1, 0, 0, 1]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0

    def test_known_case_precision_recall(self):
        """Test with a known case: TP=2, FP=1, FN=1 => precision=2/3, recall=2/3, f1=2/3."""
        y_true = [1, 1, 0, 0, 1]
        y_pred = [1, 1, 1, 0, 0]
        result = evaluate(y_true, y_pred)
        assert np.isclose(result['precision'], 2.0 / 3.0)
        assert np.isclose(result['recall'], 2.0 / 3.0)
        assert np.isclose(result['f1'], 2.0 / 3.0)

    def test_known_case_high_precision_low_recall(self):
        """Test: TP=1, FP=0, FN=2 => precision=1.0, recall=1/3."""
        y_true = [1, 1, 1, 0]
        y_pred = [1, 0, 0, 0]
        result = evaluate(y_true, y_pred)
        assert result['precision'] == 1.0
        assert np.isclose(result['recall'], 1.0 / 3.0)
        expected_f1 = 2.0 * 1.0 * (1.0 / 3.0) / (1.0 + 1.0 / 3.0)
        assert np.isclose(result['f1'], expected_f1)

    def test_known_case_low_precision_high_recall(self):
        """Test: TP=2, FP=3, FN=0 => precision=2/5, recall=1.0."""
        y_true = [1, 1, 0, 0, 0]
        y_pred = [1, 1, 1, 1, 1]
        result = evaluate(y_true, y_pred)
        assert np.isclose(result['precision'], 2.0 / 5.0)
        assert result['recall'] == 1.0
        expected_f1 = 2.0 * (2.0 / 5.0) * 1.0 / ((2.0 / 5.0) + 1.0)
        assert np.isclose(result['f1'], expected_f1)


class TestEvaluateEdgeCases:
    """Tests edge cases: empty lists, mismatched lengths, single elements."""

    def test_raises_value_error_empty_lists(self):
        """Raises ValueError when both lists are empty."""
        with pytest.raises(ValueError):
            evaluate([], [])

    def test_raises_value_error_mismatched_lengths(self):
        """Raises ValueError when lists have different lengths."""
        with pytest.raises(ValueError):
            evaluate([1, 0, 1], [1, 0])

    def test_raises_value_error_longer_first(self):
        """Raises ValueError when y_true is longer than y_pred."""
        with pytest.raises(ValueError):
            evaluate([1, 0, 1, 0], [1, 0])

    def test_raises_value_error_longer_second(self):
        """Raises ValueError when y_pred is longer than y_true."""
        with pytest.raises(ValueError):
            evaluate([1, 0], [1, 0, 1, 0])

    def test_single_element_anomaly_correct(self):
        """Single element that is an anomaly correctly detected."""
        result = evaluate([1], [1])
        assert result['precision'] == 1.0
        assert result['recall'] == 1.0
        assert result['f1'] == 1.0

    def test_single_element_anomaly_missed(self):
        """Single anomaly missed: precision=0, recall=0."""
        result = evaluate([1], [0])
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0

    def test_single_element_normal_correct(self):
        """Single normal element correctly identified as normal."""
        result = evaluate([0], [0])
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0

    def test_single_element_normal_predicted_anomaly(self):
        """Single normal element falsely predicted as anomaly."""
        result = evaluate([0], [1])
        assert result['precision'] == 0.0
        assert result['recall'] == 0.0
        assert result['f1'] == 0.0


class TestEvaluateReturnType:
    """Tests that the return type and structure are correct."""

    def test_returns_dict_with_three_keys(self):
        """Returns a dict with exactly 'precision', 'recall', 'f1' keys."""
        result = evaluate([1, 0, 1], [1, 0, 0])
        assert isinstance(result, dict)
        assert set(result.keys()) == {'precision', 'recall', 'f1'}

    def test_all_values_are_float(self):
        """All metric values are floats."""
        result = evaluate([1, 0, 1, 1], [1, 1, 0, 1])
        for key in ('precision', 'recall', 'f1'):
            assert isinstance(result[key], float)

    def test_values_in_unit_interval(self):
        """All metric values are in [0.0, 1.0]."""
        result = evaluate([1, 1, 0, 0, 1, 0], [1, 0, 1, 0, 1, 0])
        for key in ('precision', 'recall', 'f1'):
            assert 0.0 <= result[key] <= 1.0

    def test_input_lists_not_modified(self):
        """Input lists are not modified by the function."""
        y_true = [1, 0, 1, 0, 1]
        y_pred = [0, 1, 0, 1, 1]
        y_true_copy = y_true.copy()
        y_pred_copy = y_pred.copy()
        evaluate(y_true, y_pred)
        assert y_true == y_true_copy
        assert y_pred == y_pred_copy
