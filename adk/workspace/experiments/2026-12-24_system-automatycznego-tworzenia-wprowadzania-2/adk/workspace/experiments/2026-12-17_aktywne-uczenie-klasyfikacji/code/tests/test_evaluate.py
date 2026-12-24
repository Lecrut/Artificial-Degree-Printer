import numpy as np
import pandas as pd
import pytest
from evaluate import compute_accuracy, compute_f1_macro, compute_auc_learning_curve, compute_labels_to_threshold, evaluate_experiment_results

def test_compute_accuracy_perfect():
    y_true = np.array([0, 1, 2, 3, 4])
    y_pred = np.array([0, 1, 2, 3, 4])
    result = compute_accuracy(y_true, y_pred)
    assert isinstance(result, float)
    assert result == pytest.approx(1.0)

def test_compute_accuracy_partial():
    y_true = np.array([0, 1, 2, 3, 4])
    y_pred = np.array([0, 1, 2, 3, 99])
    result = compute_accuracy(y_true, y_pred)
    assert isinstance(result, float)
    assert result == pytest.approx(0.8)

def test_compute_accuracy_returns_float_in_range():
    y_true = np.array([0, 1, 1, 0])
    y_pred = np.array([0, 1, 0, 0])
    result = compute_accuracy(y_true, y_pred)
    assert isinstance(result, float)
    assert 0.0 <= result <= 1.0

def test_compute_accuracy_empty():
    y_true = np.array([], dtype=int)
    y_pred = np.array([], dtype=int)
    result = compute_accuracy(y_true, y_pred)
    assert result == 0.0

def test_compute_f1_macro_perfect():
    y_true = np.array([0, 1, 2, 0, 1, 2])
    y_pred = np.array([0, 1, 2, 0, 1, 2])
    result = compute_f1_macro(y_true, y_pred)
    assert isinstance(result, float)
    assert result == pytest.approx(1.0)

def test_compute_f1_macro_imperfect():
    y_true = np.array([0, 0, 0, 1, 1, 1])
    y_pred = np.array([0, 0, 1, 0, 1, 1])
    result = compute_f1_macro(y_true, y_pred)
    assert isinstance(result, float)
    assert 0.0 < result < 1.0

def test_compute_f1_macro_lower_than_accuracy():
    y_true = np.array([0, 0, 0, 0, 0, 1])
    y_pred = np.array([0, 0, 0, 0, 0, 0])
    acc = compute_accuracy(y_true, y_pred)
    f1 = compute_f1_macro(y_true, y_pred)
    assert f1 < acc

def test_compute_f1_macro_empty():
    y_true = np.array([], dtype=int)
    y_pred = np.array([], dtype=int)
    result = compute_f1_macro(y_true, y_pred)
    assert result == 0.0

def test_compute_auc_learning_curve_monotone():
    budgets = [10, 20, 30]
    scores = [0.5, 0.7, 0.9]
    result = compute_auc_learning_curve(budgets, scores)
    assert isinstance(result, float)
    assert 0.5 < result < 0.9

def test_compute_auc_learning_curve_flat():
    budgets = [10, 20, 30]
    scores = [0.7, 0.7, 0.7]
    result = compute_auc_learning_curve(budgets, scores)
    assert result == pytest.approx(0.7, abs=1e-09)

def test_compute_auc_learning_curve_single_element():
    budgets = [10]
    scores = [0.8]
    result = compute_auc_learning_curve(budgets, scores)
    assert result == pytest.approx(0.8)

def test_compute_auc_learning_curve_empty():
    result = compute_auc_learning_curve([], [])
    assert result == 0.0

def test_compute_auc_learning_curve_two_elements():
    budgets = [10, 20]
    scores = [0.5, 0.9]
    result = compute_auc_learning_curve(budgets, scores)
    expected = (0.5 + 0.9) / 2.0
    assert result == pytest.approx(expected)

def test_compute_labels_to_threshold_found():
    budgets = [10, 20, 30, 40]
    scores = [0.5, 0.7, 0.8, 0.95]
    result = compute_labels_to_threshold(budgets, scores, 0.85)
    assert result == 40

def test_compute_labels_to_threshold_exact():
    budgets = [10, 20, 30]
    scores = [0.5, 0.8, 0.9]
    result = compute_labels_to_threshold(budgets, scores, 0.8)
    assert result == 20

def test_compute_labels_to_threshold_not_reached():
    budgets = [10, 20, 30]
    scores = [0.5, 0.6, 0.7]
    result = compute_labels_to_threshold(budgets, scores, 0.95)
    assert result == -1

def test_compute_labels_to_threshold_returns_int():
    budgets = [10, 20, 30]
    scores = [0.5, 0.8, 0.9]
    result = compute_labels_to_threshold(budgets, scores, 0.8)
    assert isinstance(result, int)

def test_evaluate_experiment_results_basic():
    results = [{'method': 'random_sampling', 'dataset': 'digits', 'seed': 42, 'budgets': [10, 20, 30], 'accuracy': [0.5, 0.7, 0.9], 'f1_macro': [0.4, 0.65, 0.88], 'full_model_accuracy': 0.95}, {'method': 'random_sampling', 'dataset': 'digits', 'seed': 123, 'budgets': [10, 20, 30], 'accuracy': [0.55, 0.72, 0.88], 'f1_macro': [0.45, 0.67, 0.86], 'full_model_accuracy': 0.94}]
    output = evaluate_experiment_results(results)
    assert isinstance(output, list)
    assert len(output) > 0
    for row in output:
        assert 'method' in row
        assert 'metric' in row
        assert 'value' in row
        assert 'n_runs' in row
        assert row['method'] == 'random_sampling'
        assert row['metric'] in ('accuracy', 'f1_macro', 'auc_learning_curve', 'labels_to_target')

def test_evaluate_experiment_results_aggregate_rows_present():
    results = [{'method': 'random_sampling', 'dataset': 'digits', 'seed': 42, 'budgets': [10, 20, 30], 'accuracy': [0.5, 0.7, 0.9], 'f1_macro': [0.4, 0.65, 0.88]}, {'method': 'random_sampling', 'dataset': 'wine', 'seed': 42, 'budgets': [10, 20, 30], 'accuracy': [0.4, 0.6, 0.85], 'f1_macro': [0.35, 0.55, 0.83]}]
    output = evaluate_experiment_results(results)
    settings = [row.get('setting', '') for row in output]
    assert '' in settings

def test_evaluate_experiment_results_metrics_complete():
    results = [{'method': 'uncertainty', 'dataset': 'breast_cancer', 'seed': 0, 'budgets': [5, 10, 15], 'accuracy': [0.6, 0.8, 0.95], 'f1_macro': [0.55, 0.78, 0.94], 'full_model_accuracy': 0.96}]
    output = evaluate_experiment_results(results)
    metrics_found = {row['metric'] for row in output}
    assert 'accuracy' in metrics_found
    assert 'f1_macro' in metrics_found
    assert 'auc_learning_curve' in metrics_found
    assert 'labels_to_target' in metrics_found

def test_evaluate_experiment_results_auc_std_dev_nonzero():
    results = [{'method': 'random_sampling', 'dataset': 'digits', 'seed': 42, 'budgets': [10, 20, 30], 'accuracy': [0.5, 0.7, 0.9], 'f1_macro': [0.4, 0.65, 0.88], 'full_model_accuracy': 0.95}, {'method': 'random_sampling', 'dataset': 'digits', 'seed': 123, 'budgets': [10, 20, 30], 'accuracy': [0.3, 0.5, 0.7], 'f1_macro': [0.25, 0.45, 0.68], 'full_model_accuracy': 0.8}]
    output = evaluate_experiment_results(results)
    auc_rows = [row for row in output if row['metric'] == 'auc_learning_curve']
    assert len(auc_rows) > 0
    assert auc_rows[0]['std_dev'] > 0.0

def test_evaluate_experiment_results_labels_std_dev_nonzero():
    """labels_to_target row is produced with real std_dev across seeds."""
    results = [{'method': 'random_sampling', 'dataset': 'digits', 'seed': 42, 'budgets': [10, 20, 30, 40], 'accuracy': [0.5, 0.7, 0.8, 0.95], 'f1_macro': [0.4, 0.65, 0.78, 0.93], 'full_model_accuracy': 0.95}, {'method': 'random_sampling', 'dataset': 'digits', 'seed': 123, 'budgets': [10, 20, 30, 40], 'accuracy': [0.2, 0.3, 0.4, 0.5], 'f1_macro': [0.15, 0.25, 0.35, 0.45], 'full_model_accuracy': 0.5}]
    output = evaluate_experiment_results(results)
    ltt_rows = [row for row in output if row['metric'] == 'labels_to_target']
    assert len(ltt_rows) > 0
    assert ltt_rows[0]['std_dev'] > 0.0
