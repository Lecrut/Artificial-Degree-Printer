import pytest
from evaluator import compute_metrics, aggregate_results

class TestComputeMetrics:

    def test_returns_required_keys(self):
        y_true = [0, 0, 1, 1]
        y_pred = [0, 0, 1, 1]
        result = compute_metrics(y_true, y_pred)
        assert set(result.keys()) == {'precision', 'recall', 'f1_score'}

    def test_perfect_detection(self):
        y_true = [0, 1, 0, 1, 0, 1]
        y_pred = [0, 1, 0, 1, 0, 1]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(1.0)
        assert result['recall'] == pytest.approx(1.0)
        assert result['f1_score'] == pytest.approx(1.0)

    def test_no_positive_predictions(self):
        y_true = [0, 1, 0, 1]
        y_pred = [0, 0, 0, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['f1_score'] == pytest.approx(0.0)

    def test_no_true_anomalies(self):
        y_true = [0, 0, 0, 0]
        y_pred = [0, 1, 0, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['f1_score'] == pytest.approx(0.0)

    def test_all_anomalies_predicted(self):
        y_true = [0, 1, 0, 1]
        y_pred = [1, 1, 1, 1]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(0.5)
        assert result['recall'] == pytest.approx(1.0)
        assert result['f1_score'] == pytest.approx(2 * 0.5 * 1.0 / (0.5 + 1.0))

    def test_metrics_in_zero_one_range(self):
        y_true = [1, 0, 1, 1, 0, 1, 0, 0, 1, 1]
        y_pred = [1, 0, 0, 1, 0, 0, 0, 1, 1, 1]
        result = compute_metrics(y_true, y_pred)
        for key in ['precision', 'recall', 'f1_score']:
            assert 0.0 <= result[key] <= 1.0

    def test_values_are_floats(self):
        result = compute_metrics([0, 1], [0, 1])
        for v in result.values():
            assert isinstance(v, float)

    def test_empty_lists(self):
        result = compute_metrics([], [])
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['f1_score'] == pytest.approx(0.0)

    def test_raises_value_error_on_length_mismatch(self):
        with pytest.raises(ValueError):
            compute_metrics([0, 1, 0], [0, 1])

    def test_correct_precision_recall_computation(self):
        y_true = [0, 1, 0, 1, 1]
        y_pred = [0, 1, 1, 1, 0]
        result = compute_metrics(y_true, y_pred)
        assert result['precision'] == pytest.approx(2.0 / 3.0)
        assert result['recall'] == pytest.approx(2.0 / 3.0)
        assert result['f1_score'] == pytest.approx(2 * (2.0 / 3.0) * (2.0 / 3.0) / (2.0 / 3.0 + 2.0 / 3.0))

class TestAggregateResults:

    def test_returns_required_keys(self):
        metrics = [{'precision': 0.8, 'recall': 0.7, 'f1_score': 0.75}, {'precision': 0.9, 'recall': 0.6, 'f1_score': 0.72}]
        result = aggregate_results(metrics)
        expected_keys = {'precision_mean', 'precision_std', 'recall_mean', 'recall_std', 'f1_score_mean', 'f1_score_std'}
        assert set(result.keys()) == expected_keys

    def test_empty_list_returns_all_zeros(self):
        result = aggregate_results([])
        for v in result.values():
            assert v == pytest.approx(0.0)

    def test_single_element_std_is_zero(self):
        metrics = [{'precision': 0.5, 'recall': 0.6, 'f1_score': 0.55}]
        result = aggregate_results(metrics)
        assert result['precision_mean'] == pytest.approx(0.5)
        assert result['precision_std'] == pytest.approx(0.0)
        assert result['recall_mean'] == pytest.approx(0.6)
        assert result['recall_std'] == pytest.approx(0.0)
        assert result['f1_score_mean'] == pytest.approx(0.55)
        assert result['f1_score_std'] == pytest.approx(0.0)

    def test_correct_mean_and_std(self):
        metrics = [{'precision': 0.6, 'recall': 0.8, 'f1_score': 0.65}, {'precision': 0.8, 'recall': 0.4, 'f1_score': 0.55}]
        result = aggregate_results(metrics)
        assert result['precision_mean'] == pytest.approx(0.7)
        assert result['precision_std'] == pytest.approx(0.1)
        assert result['recall_mean'] == pytest.approx(0.6)
        assert result['f1_score_mean'] == pytest.approx(0.6)

    def test_values_are_floats(self):
        metrics = [{'precision': 0.5, 'recall': 0.5, 'f1_score': 0.5}, {'precision': 0.7, 'recall': 0.3, 'f1_score': 0.4}]
        result = aggregate_results(metrics)
        for v in result.values():
            assert isinstance(v, float)

    def test_std_is_non_negative(self):
        metrics = [{'precision': 0.9, 'recall': 0.1, 'f1_score': 0.3}, {'precision': 0.2, 'recall': 0.8, 'f1_score': 0.4}, {'precision': 0.5, 'recall': 0.5, 'f1_score': 0.5}]
        result = aggregate_results(metrics)
        for key in ['precision_std', 'recall_std', 'f1_score_std']:
            assert result[key] >= 0.0
