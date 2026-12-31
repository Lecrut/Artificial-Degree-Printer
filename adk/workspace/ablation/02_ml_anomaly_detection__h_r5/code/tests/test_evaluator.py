import numpy as np
import pytest
from evaluator import compute_metrics

class TestComputeMetricsStructure:
    """Verify the structural contract of the returned dictionary."""

    def test_returns_dict_with_exactly_four_keys(self):
        y_true = np.array([0, 0, 1, 1, 0, 1])
        y_pred = np.array([0, 1, 1, 0, 0, 1])
        result = compute_metrics(y_true, y_pred)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'f1_score', 'precision', 'recall', 'auroc'}

    def test_all_values_are_python_floats(self):
        y_true = np.array([0, 1, 0, 1, 1, 0])
        y_pred = np.array([0, 1, 0, 1, 0, 1])
        result = compute_metrics(y_true, y_pred)
        for key, value in result.items():
            assert isinstance(value, float), f'{key} is {type(value)}, expected float'

    def test_metrics_in_valid_range_without_scores(self):
        y_true = np.array([0, 0, 1, 1, 0, 1])
        y_pred = np.array([0, 1, 1, 0, 0, 1])
        result = compute_metrics(y_true, y_pred)
        for key in ['f1_score', 'precision', 'recall']:
            assert 0.0 <= result[key] <= 1.0, f'{key}={result[key]} outside [0,1]'

    def test_metrics_in_valid_range_with_scores(self):
        y_true = np.array([0, 0, 1, 1, 0, 1])
        y_pred = np.array([0, 1, 1, 0, 0, 1])
        y_scores = np.array([0.1, 0.4, 0.35, 0.8, 0.2, 0.9])
        result = compute_metrics(y_true, y_pred, y_scores)
        for key in ['f1_score', 'precision', 'recall', 'auroc']:
            assert 0.0 <= result[key] <= 1.0, f'{key}={result[key]} outside [0,1]'

class TestComputeMetricsCorrectness:
    """Positive tests verifying metrics detect real detection performance."""

    def test_perfect_prediction_yields_one_f1(self):
        y_true = np.array([0, 1, 0, 1, 0, 1, 1, 0])
        y_pred = np.array([0, 1, 0, 1, 0, 1, 1, 0])
        result = compute_metrics(y_true, y_pred)
        assert result['f1_score'] == pytest.approx(1.0)
        assert result['precision'] == pytest.approx(1.0)
        assert result['recall'] == pytest.approx(1.0)

    def test_partial_detection_has_meaningful_f1(self):
        """Detector finds some anomalies but not all — f1 should be between 0 and 1 exclusive."""
        y_true = np.array([0, 0, 1, 1, 1, 1, 0, 1])
        y_pred = np.array([0, 0, 1, 0, 1, 0, 0, 1])
        result = compute_metrics(y_true, y_pred)
        assert 0.0 < result['f1_score'] < 1.0
        assert result['recall'] == pytest.approx(0.6)

    def test_all_wrong_predictions_yield_zero_f1(self):
        """Predictor is maximally wrong — every prediction flipped."""
        y_true = np.array([0, 0, 1, 1, 0, 1])
        y_pred = np.array([1, 1, 0, 0, 1, 0])
        result = compute_metrics(y_true, y_pred)
        assert result['f1_score'] == pytest.approx(0.0)

    def test_precision_equals_tp_over_predicted_positives(self):
        """Precision = TP / (TP + FP) computed independently."""
        y_true = np.array([0, 1, 1, 0, 1, 0, 1])
        y_pred = np.array([0, 1, 0, 0, 1, 1, 1])
        result = compute_metrics(y_true, y_pred)
        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        fp = int(np.sum((y_true == 0) & (y_pred == 1)))
        expected_precision = tp / (tp + fp) if tp + fp > 0 else 0.0
        assert result['precision'] == pytest.approx(expected_precision)

    def test_recall_equals_tp_over_actual_positives(self):
        """Recall = TP / (TP + FN) computed independently."""
        y_true = np.array([0, 1, 1, 0, 1, 0, 1])
        y_pred = np.array([0, 1, 0, 0, 1, 1, 1])
        result = compute_metrics(y_true, y_pred)
        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        fn = int(np.sum((y_true == 1) & (y_pred == 0)))
        expected_recall = tp / (tp + fn) if tp + fn > 0 else 0.0
        assert result['recall'] == pytest.approx(expected_recall)

    def test_high_scores_for_detected_anomalies_yield_high_auroc(self):
        """When anomaly scores are well-separated, AUROC should be close to 1."""
        y_true = np.array([0, 0, 0, 0, 1, 1, 1, 1])
        y_pred = np.array([0, 0, 0, 1, 1, 1, 1, 1])
        y_scores = np.array([0.1, 0.15, 0.2, 0.25, 0.7, 0.75, 0.8, 0.9])
        result = compute_metrics(y_true, y_pred, y_scores)
        assert result['auroc'] > 0.9

class TestComputeMetricsEdgeCases:
    """Edge-case handling as described in the interface docstring."""

    def test_y_true_all_zeros_defaults(self):
        """No anomalies in ground truth: precision, recall, f1, auroc all 0.0."""
        y_true = np.array([0, 0, 0, 0])
        y_pred = np.array([0, 0, 0, 0])
        result = compute_metrics(y_true, y_pred)
        assert result['f1_score'] == pytest.approx(0.0)
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['auroc'] == pytest.approx(0.0)

    def test_y_pred_all_zeros_when_anomalies_exist(self):
        """Predictor misses all anomalies: precision 0, recall 0, f1 0."""
        y_true = np.array([0, 1, 0, 1, 1, 0])
        y_pred = np.array([0, 0, 0, 0, 0, 0])
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['f1_score'] == pytest.approx(0.0)

    def test_auroc_zero_when_no_scores_provided(self):
        """Without y_scores the auroc key is 0.0."""
        y_true = np.array([0, 1, 0, 1])
        y_pred = np.array([0, 1, 1, 0])
        result = compute_metrics(y_true, y_pred)
        assert result['auroc'] == pytest.approx(0.0)

    def test_raises_value_error_on_length_mismatch(self):
        """Different lengths for y_true and y_pred must raise ValueError."""
        y_true = np.array([0, 1, 0, 1])
        y_pred = np.array([0, 1, 0])
        with pytest.raises(ValueError):
            compute_metrics(y_true, y_pred)

    def test_flattens_2d_input(self):
        """2-D arrays are raveled to 1-D before computation."""
        y_true = np.array([[0, 1], [1, 0]])
        y_pred = np.array([[0, 1], [1, 1]])
        result = compute_metrics(y_true, y_pred)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'f1_score', 'precision', 'recall', 'auroc'}
        assert result['f1_score'] > 0.0
