import pytest
from src.evaluation import calculate_metrics


def test_length_mismatch_raises():
    """Tests that mismatched input lengths raise a ValueError."""
    with pytest.raises(ValueError):
        calculate_metrics([1], [0, 0])


def test_perfect_detection_all_metrics_one():
    """Tests that perfect detection yields 1.0 for all metrics."""
    predictions = [1, 1, 0, 0]
    ground_truth = [1, 1, 0, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['F1_score'] == 1.0
    assert metrics['Sensitivity'] == 1.0
    assert metrics['False_Positive_Rate'] == 0.0


def test_no_anomalies_predicted():
    """Tests metrics when ground truth has anomalies but model predicts none."""
    predictions = [0, 0]
    ground_truth = [1, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['F1_score'] == 0.0
    assert metrics['Sensitivity'] == 0.0
    assert metrics['False_Positive_Rate'] == 0.0


def test_all_anomalies_predicted():
    """Tests metrics when model predicts all as anomalies, including negatives."""
    predictions = [1, 1]
    ground_truth = [1, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['F1_score'] == pytest.approx(2.0 / 3.0)
    assert metrics['Sensitivity'] == 1.0
    assert metrics['False_Positive_Rate'] == 1.0


def test_no_anomalies_in_ground_truth():
    """Tests handling when there are no actual positives (Sensitivity should be 0.0)."""
    predictions = [0, 1]
    ground_truth = [0, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['F1_score'] == 0.0
    assert metrics['Sensitivity'] == 0.0
    assert metrics['False_Positive_Rate'] == 0.5


def test_complex_scenario():
    """Tests a scenario with mixed TP, TN, FP, FN."""
    predictions = [1, 1, 0, 1, 0]
    ground_truth = [1, 0, 1, 1, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['Sensitivity'] == pytest.approx(2.0 / 3.0)
    assert metrics['False_Positive_Rate'] == pytest.approx(0.5)
    assert metrics['F1_score'] == pytest.approx(2.0 / 3.0)
