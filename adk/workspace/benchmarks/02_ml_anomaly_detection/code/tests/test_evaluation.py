import pytest
from evaluation import calculate_metrics


def test_perfect_classification():
    """Test that perfect predictions yield perfect metrics."""
    ground_truth = [0, 1, 1, 0, 1]
    predictions = [0, 1, 1, 0, 1]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['accuracy'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert metrics['f1_score'] == 1.0


def test_all_correct_negative():
    """Test case where all samples are negative and predictions are correct."""
    ground_truth = [0, 0, 0, 0]
    predictions = [0, 0, 0, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['accuracy'] == 1.0
    # Precision: 0 positive predictions -> 0.0
    assert metrics['precision'] == 0.0
    # Recall: 0 actual positives -> 0.0
    assert metrics['recall'] == 0.0
    # F1: both 0 -> 0.0
    assert metrics['f1_score'] == 0.0


def test_all_correct_positive():
    """Test case where all samples are positive and predictions are correct."""
    ground_truth = [1, 1, 1, 1]
    predictions = [1, 1, 1, 1]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['accuracy'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert metrics['f1_score'] == 1.0


def test_no_positive_predictions():
    """Test precision when no positive predictions are made."""
    ground_truth = [0, 1, 1, 0]
    predictions = [0, 0, 0, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    # 2 correct out of 4
    assert metrics['accuracy'] == 0.5
    # 0 positive predictions -> precision 0.0
    assert metrics['precision'] == 0.0
    # 0 correct positives out of 2 actual -> recall 0.0
    assert metrics['recall'] == 0.0
    assert metrics['f1_score'] == 0.0


def test_no_actual_positive():
    """Test recall when no actual positive samples exist."""
    ground_truth = [0, 0, 0, 0]
    predictions = [1, 0, 0, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    # 3 correct out of 4
    assert metrics['accuracy'] == 0.75
    # 1 positive prediction, 0 correct -> precision 0.0
    assert metrics['precision'] == 0.0
    # 0 actual positives -> recall 0.0
    assert metrics['recall'] == 0.0
    assert metrics['f1_score'] == 0.0


def test_mixed_performance():
    """Test a mixed scenario with known reference values."""
    ground_truth = [1, 1, 0, 1, 0]
    predictions = [1, 0, 1, 1, 0]
    
    # GP: 1, 1, 0, 1, 0
    # PR: 1, 0, 1, 1, 0
    # TP: 1 (idx 0), 1 (idx 3) -> 2
    # TN: 1 (idx 4) -> 1
    # FP: 1 (idx 2) -> 1
    # FN: 1 (idx 1) -> 1
    
    # Accuracy: (2+1)/5 = 0.6
    # Precision: 2 / (2+1) = 2/3
    # Recall: 2 / (2+1) = 2/3
    # F1: 2 * (2/3 * 2/3) / (2/3 + 2/3) = 2/3
    
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['accuracy'] == pytest.approx(0.6)
    assert metrics['precision'] == pytest.approx(2/3)
    assert metrics['recall'] == pytest.approx(2/3)
    assert metrics['f1_score'] == pytest.approx(2/3)


def test_all_wrong():
    """Test case where all predictions are wrong."""
    ground_truth = [0, 1, 0, 1]
    predictions = [1, 0, 1, 0]
    metrics = calculate_metrics(predictions, ground_truth)
    assert metrics['accuracy'] == 0.0
    # TP: 0, FP: 2, FN: 2, TN: 0
    # Precision: 0 / (0+2) = 0.0
    # Recall: 0 / (0+2) = 0.0
    assert metrics['precision'] == 0.0
    assert metrics['recall'] == 0.0
    assert metrics['f1_score'] == 0.0


def test_return_type():
    """Test that the function returns a dictionary of floats."""
    ground_truth = [0, 1]
    predictions = [0, 1]
    metrics = calculate_metrics(predictions, ground_truth)
    assert isinstance(metrics, dict)
    assert 'accuracy' in metrics
    assert 'precision' in metrics
    assert 'recall' in metrics
    assert 'f1_score' in metrics
    for key, value in metrics.items():
        assert isinstance(value, float)
