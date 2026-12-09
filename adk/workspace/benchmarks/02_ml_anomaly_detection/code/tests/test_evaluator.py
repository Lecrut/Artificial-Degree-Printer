import pytest
from evaluation.evaluator import evaluate_metrics

def test_perfect_detection():
    y_true = [0, 1, 0, 1]
    y_pred = [0, 1, 0, 1]
    result = evaluate_metrics(y_true, y_pred)
    assert result['precision'] == 1.0
    assert result['recall'] == 1.0
    assert result['f1_score'] == 1.0

def test_no_anomalies():
    y_true = [0, 0, 0, 0]
    y_pred = [0, 0, 0, 0]
    result = evaluate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1_score'] == 0.0

def test_all_false_positives():
    y_true = [0, 0, 0, 0]
    y_pred = [1, 1, 1, 1]
    result = evaluate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1_score'] == 0.0

def test_partial_detection():
    # 2 TP, 1 FP, 1 FN
    y_true = [1, 1, 0, 1, 0]
    y_pred = [1, 1, 1, 0, 0]
    # Precision = 2/3, Recall = 2/3
    result = evaluate_metrics(y_true, y_pred)
    assert pytest.approx(result['precision'], abs=1e-6) == 2.0 / 3.0
    assert pytest.approx(result['recall'], abs=1e-6) == 2.0 / 3.0
    assert pytest.approx(result['f1_score'], abs=1e-6) == 2.0 / 3.0

def test_only_false_negatives():
    # TP=0, FP=0, FN=1
    y_true = [1, 0, 0]
    y_pred = [0, 0, 0]
    result = evaluate_metrics(y_true, y_pred)
    assert result['precision'] == 0.0
    assert result['recall'] == 0.0
    assert result['f1_score'] == 0.0
