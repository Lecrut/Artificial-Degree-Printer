import numpy as np
import pytest
from src.evaluation import compute_metrics


def test_perfect_detection_metrics():
    """Test metrics for a perfect prediction."""
    true_labels = [0, 0, 1, 1]
    pred_labels = [0, 0, 1, 1]
    metrics = compute_metrics(true_labels, pred_labels)
    
    assert "f1" in metrics
    assert "precision" in metrics
    assert "recall" in metrics
    assert "auc" in metrics
    
    assert isinstance(metrics["f1"], float)
    assert isinstance(metrics["precision"], float)
    assert isinstance(metrics["recall"], float)
    assert isinstance(metrics["auc"], float)
    
    assert np.isclose(metrics["f1"], 1.0)
    assert np.isclose(metrics["precision"], 1.0)
    assert np.isclose(metrics["recall"], 1.0)
    assert np.isclose(metrics["auc"], 1.0)


def test_all_normal_detected_as_normal():
    """Test case where all are normal and predicted as normal (single class)."""
    true_labels = [0, 0, 0]
    pred_labels = [0, 0, 0]
    metrics = compute_metrics(true_labels, pred_labels)
    
    assert np.isclose(metrics["f1"], 0.0)
    assert np.isclose(metrics["precision"], 0.0)
    assert np.isclose(metrics["recall"], 0.0)
    assert np.isclose(metrics["auc"], 0.5)


def test_all_anomaly_detected_as_anomaly():
    """Test case where all are anomaly and predicted as anomaly (single class)."""
    true_labels = [1, 1, 1]
    pred_labels = [1, 1, 1]
    metrics = compute_metrics(true_labels, pred_labels)
    
    assert np.isclose(metrics["f1"], 1.0)
    assert np.isclose(metrics["precision"], 1.0)
    assert np.isclose(metrics["recall"], 1.0)
    assert np.isclose(metrics["auc"], 0.5)


def test_completely_wrong_predictions():
    """Test case where predictions are completely inverted."""
    true_labels = [0, 0, 1, 1]
    pred_labels = [1, 1, 0, 0]
    metrics = compute_metrics(true_labels, pred_labels)
    
    assert np.isclose(metrics["f1"], 0.0)
    assert np.isclose(metrics["precision"], 0.0)
    assert np.isclose(metrics["recall"], 0.0)
    assert np.isclose(metrics["auc"], 0.0)


def test_partial_detection_f1_formula():
    """Test F1, precision, recall with a known partial detection case."""
    # True: [0, 1, 0, 1]
    # Pred: [0, 1, 1, 1]
    # TP=2 (indices 1, 3), FP=1 (index 2), FN=0, TN=1 (index 0)
    # Precision = 2/3
    # Recall = 2/2 = 1.0
    # F1 = 2 * P * R / (P + R) = 2 * (2/3) * 1 / (2/3 + 1) = (4/3) / (5/3) = 0.8
    true_labels = [0, 1, 0, 1]
    pred_labels = [0, 1, 1, 1]
    metrics = compute_metrics(true_labels, pred_labels)
    
    assert np.isclose(metrics["f1"], 0.8)
    assert np.isclose(metrics["precision"], 2/3)
    assert np.isclose(metrics["recall"], 1.0)


def test_zero_division_edge_case_no_pred_anomalies():
    """Test when no anomalies are predicted but some exist."""
    true_labels = [0, 1, 0, 1]
    pred_labels = [0, 0, 0, 0]
    metrics = compute_metrics(true_labels, pred_labels)
    
    # TP=0, FP=0, FN=2, TN=2
    # Precision = 0/0 -> 0 (sklearn default) or 0? Usually 0.0 if zero_division=0
    # Recall = 0/2 = 0.0
    # F1 = 0.0
    assert np.isclose(metrics["f1"], 0.0)
    assert np.isclose(metrics["precision"], 0.0)
    assert np.isclose(metrics["recall"], 0.0)


def test_zero_division_edge_case_no_true_anomalies():
    """Test when no anomalies are in ground truth but some are predicted."""
    true_labels = [0, 0, 0, 0]
    pred_labels = [0, 1, 0, 1]
    metrics = compute_metrics(true_labels, pred_labels)
    
    # TP=0, FP=2, FN=0, TN=2
    # Precision = 0/2 = 0.0
    # Recall = 0/0 -> 0.0 (sklearn default) or 1.0? Usually 0.0 if zero_division=0
    # F1 = 0.0
    assert np.isclose(metrics["f1"], 0.0)
    assert np.isclose(metrics["precision"], 0.0)
    assert np.isclose(metrics["recall"], 0.0)
