import numpy as np
import pytest
from src.evaluation import calculate_metrics


def test_perfect_detection():
    """Test case where predictions perfectly match ground truth."""
    y_true = [0, 0, 1, 1, 1]
    y_pred = [0, 0, 1, 1, 1]
    metrics = calculate_metrics(y_true, y_pred)
    
    assert isinstance(metrics, dict)
    assert "F1_score" in metrics
    assert "Precision" in metrics
    assert "Recall" in metrics
    
    assert metrics["F1_score"] == 1.0
    assert metrics["Precision"] == 1.0
    assert metrics["Recall"] == 1.0


def test_no_anomalies_detected():
    """Test case where no anomalies are predicted (all zeros)."""
    y_true = [0, 0, 1, 1, 1]
    y_pred = [0, 0, 0, 0, 0]
    metrics = calculate_metrics(y_true, y_pred)
    
    # No TP, FP=0, FN=3
    # Precision = 0/0 -> 0.0
    # Recall = 0/3 -> 0.0
    # F1 = 0
    assert metrics["F1_score"] == 0.0
    assert metrics["Precision"] == 0.0
    assert metrics["Recall"] == 0.0


def test_all_anomalies_detected_but_noise():
    """Test case where all inputs are predicted as anomalies, but some are negative."""
    y_true = [0, 0, 1, 1, 1]
    y_pred = [1, 1, 1, 1, 1]
    metrics = calculate_metrics(y_true, y_pred)
    
    # TP = 3, FP = 2, FN = 0
    # Precision = 3 / (3+2) = 0.6
    # Recall = 3 / (3+0) = 1.0
    # F1 = 2 * (0.6 * 1.0) / (0.6 + 1.0) = 1.2 / 1.6 = 0.75
    assert np.isclose(metrics["Precision"], 0.6)
    assert np.isclose(metrics["Recall"], 1.0)
    assert np.isclose(metrics["F1_score"], 0.75)


def test_zero_division_case_for_precision():
    """Test case where there are no positive predictions (denominator for precision is 0)."""
    y_true = [1, 1, 1]
    y_pred = [0, 0, 0]
    metrics = calculate_metrics(y_true, y_pred)
    
    assert metrics["Precision"] == 0.0
    assert metrics["Recall"] == 0.0
    assert metrics["F1_score"] == 0.0


def test_zero_division_case_for_recall():
    """Test case where there are no true positives (denominator for recall is 0)."""
    y_true = [0, 0, 0]
    y_pred = [1, 1, 1]
    metrics = calculate_metrics(y_true, y_pred)
    
    # TP=0, FP=3, FN=0
    # Precision = 0/3 = 0.0
    # Recall = 0/0 -> 0.0 (since no true positives exist)
    # F1 = 0.0
    assert metrics["Precision"] == 0.0
    assert metrics["Recall"] == 0.0
    assert metrics["F1_score"] == 0.0


def test_mixed_prediction():
    """Test case with a mix of correct and incorrect predictions."""
    # y_true: 0, 0, 0, 1, 1, 1, 1, 1
    # y_pred: 0, 1, 0, 1, 0, 1, 1, 1
    
    # Indices:
    # 0: T=0, P=0 (TN)
    # 1: T=0, P=1 (FP)
    # 2: T=0, P=0 (TN)
    # 3: T=1, P=1 (TP)
    # 4: T=1, P=0 (FN)
    # 5: T=1, P=1 (TP)
    # 6: T=1, P=1 (TP)
    # 7: T=1, P=1 (TP)
    
    y_true = [0, 0, 0, 1, 1, 1, 1, 1]
    y_pred = [0, 1, 0, 1, 0, 1, 1, 1]
    
    TP = 4
    FP = 1
    FN = 1
    
    expected_precision = TP / (TP + FP)  # 4/5 = 0.8
    expected_recall = TP / (TP + FN)     # 4/5 = 0.8
    expected_f1 = 2 * (expected_precision * expected_recall) / (expected_precision + expected_recall) # 0.8
    
    metrics = calculate_metrics(y_true, y_pred)
    
    assert np.isclose(metrics["Precision"], expected_precision)
    assert np.isclose(metrics["Recall"], expected_recall)
    assert np.isclose(metrics["F1_score"], expected_f1)


def test_types():
    """Test that the returned values are floats."""
    y_true = [0, 1]
    y_pred = [0, 1]
    metrics = calculate_metrics(y_true, y_pred)
    
    for key in ["F1_score", "Precision", "Recall"]:
        assert isinstance(metrics[key], float)


def test_edge_case_single_element():
    """Test with a single positive and single negative."""
    y_true = [0, 1]
    y_pred = [0, 1]
    metrics = calculate_metrics(y_true, y_pred)
    
    assert metrics["F1_score"] == 1.0
    assert metrics["Precision"] == 1.0
    assert metrics["Recall"] == 1.0
    
    y_true = [0, 1]
    y_pred = [1, 0]
    metrics = calculate_metrics(y_true, y_pred)
    
    assert metrics["F1_score"] == 0.0
    assert metrics["Precision"] == 0.0
    assert metrics["Recall"] == 0.0
