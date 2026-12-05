import pytest
from typing import List
import numpy as np
from evaluation import evaluate_predictions

def test_perfect_detection() -> None:
    """Test case where predictions are perfectly correct (all ones for anomalies, zeros for normal)."""
    y_true: List[int] = [0, 0, 1, 1]
    y_pred: List[float] = [0.0, 0.0, 1.0, 1.0]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert 0.0 <= metrics['auc_roc'] <= 1.0

def test_perfect_detection_with_scores():
    """Test with continuous scores that are perfectly separated."""
    y_true: List[int] = [0, 0, 1, 1]
    y_pred: List[float] = [0.1, 0.2, 0.9, 0.95]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert metrics['auc_roc'] == 1.0

def test_no_anomalies():
    """Test case where y_true has no anomalies (all zeros)."""
    y_true: List[int] = [0, 0, 0, 0]
    y_pred: List[float] = [0.1, 0.2, 0.3, 0.4]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert isinstance(metrics['auc_roc'], float)

def test_all_false_positives() -> None:
    """Test case where predictions claim anomalies for all normal points."""
    y_true: List[int] = [1, 1, 0, 0]
    y_pred: List[float] = [0.0, 0.0, 0.0, 0.0]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 0.0
    assert 0.0 <= metrics['auc_roc'] <= 1.0

def test_inverted_predictions():
    """Test with continuous scores perfectly inverted."""
    y_true: List[int] = [0, 0, 1, 1]
    y_pred: List[float] = [0.9, 0.95, 0.1, 0.2]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 0.0
    assert metrics['precision'] == 0.0
    assert metrics['recall'] == 0.0
    assert metrics['auc_roc'] == 0.0

def test_partial_detection():
    """Test with partial correctness."""
    y_true: List[int] = [0, 1, 0, 1]
    y_pred: List[float] = [0.6, 0.8, 0.2, 0.4]
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['precision'] == 0.5
    assert metrics['recall'] == 0.5
    assert metrics['f1_score'] == 0.5
    assert metrics['auc_roc'] == 0.75

def test_mismatched_lengths():
    """Test that ValueError is raised for mismatched lengths."""
    y_true: List[int] = [0, 1, 0]
    y_pred: List[float] = [0.1, 0.2]
    with pytest.raises(ValueError):
        evaluate_predictions(y_true, y_pred)

def test_binary_predictions_auc() -> None:
    """Test AUC calculation for binary predictions (0/1)."""
    y_true: List[int] = [0, 1]
    y_pred: List[float] = [0.0, 1.0]
    metrics = evaluate_predictions(y_true, y_pred)
    assert 0.0 <= metrics['auc_roc'] <= 1.0
    y_true2: List[int] = [0, 1]
    y_pred2: List[float] = [1.0, 0.0]
    metrics2 = evaluate_predictions(y_true2, y_pred2)
    assert 0.0 <= metrics2['auc_roc'] <= 1.0

def test_empty_sequences():
    """Test with empty sequences."""
    y_true: List[int] = []
    y_pred: List[float] = []
    metrics = evaluate_predictions(y_true, y_pred)
    assert metrics['f1_score'] == 1.0
    assert metrics['precision'] == 1.0
    assert metrics['recall'] == 1.0
    assert 'auc_roc' in metrics
