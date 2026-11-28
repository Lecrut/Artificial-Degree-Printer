import numpy as np
from metrics import compute_metrics


def test_compute_metrics_perfect_overlap():
    """Test case where predicted mask exactly matches ground truth (all positives)."""
    gt_mask = np.array([1, 1, 0, 0, 1])
    pred_mask = np.array([1, 1, 0, 0, 1])
    result = compute_metrics(gt_mask, pred_mask)
    assert np.isclose(result["precision"], 1.0)
    assert np.isclose(result["recall"], 1.0)
    assert np.isclose(result["f1_score"], 1.0)


def test_compute_metrics_no_overlap():
    """Test case where predicted mask has no overlap with ground truth positives."""
    gt_mask = np.array([1, 0, 0])
    pred_mask = np.array([0, 0, 1])
    result = compute_metrics(gt_mask, pred_mask)
    assert np.isclose(result["precision"], 0.0)
    assert np.isclose(result["recall"], 0.0)
    assert np.isclose(result["f1_score"], 0.0)


def test_compute_metrics_empty_ground_truth():
    """Test case where there are no anomalies in ground truth."""
    gt_mask = np.array([0, 0, 0, 0])
    pred_mask = np.array([1, 0, 0, 0])
    result = compute_metrics(gt_mask, pred_mask)
    # Precision: TP / (TP + FP) = 0 / 1 = 0.0
    assert np.isclose(result["precision"], 0.0)
    # Recall: TP / (TP + FN) = 0 / 0 = 0.0
    assert np.isclose(result["recall"], 0.0)
    # F1: 2 * (P * R) / (P + R) = 0 / 0 = 0.0
    assert np.isclose(result["f1_score"], 0.0)


def test_compute_metrics_empty_predictions():
    """Test case where there are no anomalies predicted."""
    gt_mask = np.array([1, 1, 0])
    pred_mask = np.array([0, 0, 0])
    result = compute_metrics(gt_mask, pred_mask)
    assert np.isclose(result["precision"], 0.0)
    assert np.isclose(result["recall"], 0.0)
    assert np.isclose(result["f1_score"], 0.0)


def test_compute_metrics_partial_overlap():
    """Test case with partial overlap between predicted and ground truth masks."""
    gt_mask = np.array([1, 1, 0, 1])
    pred_mask = np.array([1, 0, 1, 0])
    
    # TP: indices where both are 1 -> index 0. Count = 1
    # FP: indices where pred is 1 and gt is 0 -> index 2. Count = 1
    # FN: indices where gt is 1 and pred is 0 -> indices 1, 3. Count = 2
    
    result = compute_metrics(gt_mask, pred_mask)
    
    # Precision = TP / (TP + FP) = 1 / (1 + 1) = 0.5
    assert np.isclose(result["precision"], 0.5)
    # Recall = TP / (TP + FN) = 1 / (1 + 2) = 1/3
    assert np.isclose(result["recall"], 1/3)
    # F1 = 2 * (P * R) / (P + R) = 2 * (0.5 * 1/3) / (0.5 + 1/3) = (1/3) / (5/6) = 2/5 = 0.4
    assert np.isclose(result["f1_score"], 0.4)


def test_compute_metrics_all_zeros():
    """Test case where both masks are all zeros."""
    gt_mask = np.array([0, 0, 0])
    pred_mask = np.array([0, 0, 0])
    result = compute_metrics(gt_mask, pred_mask)
    assert np.isclose(result["precision"], 0.0)
    assert np.isclose(result["recall"], 0.0)
    assert np.isclose(result["f1_score"], 0.0)


def test_compute_metrics_all_ones():
    """Test case where both masks are all ones."""
    gt_mask = np.array([1, 1, 1])
    pred_mask = np.array([1, 1, 1])
    result = compute_metrics(gt_mask, pred_mask)
    assert np.isclose(result["precision"], 1.0)
    assert np.isclose(result["recall"], 1.0)
    assert np.isclose(result["f1_score"], 1.0)


def test_compute_metrics_returns_dict():
    """Test that the return type is a dictionary with expected keys."""
    gt_mask = np.array([1, 0])
    pred_mask = np.array([1, 0])
    result = compute_metrics(gt_mask, pred_mask)
    assert isinstance(result, dict)
    assert "precision" in result
    assert "recall" in result
    assert "f1_score" in result


def test_compute_metrics_flat_input():
    """Test that flattened 1D arrays are handled correctly."""
    # Specification says: Ensures both inputs are 1D boolean arrays by flattening them if necessary
    gt_mask = np.array([[1], [0], [1]])
    pred_mask = np.array([[1], [1], [0]])
    
    result = compute_metrics(gt_mask, pred_mask)
    
    # TP: 1 (index 0)
    # FP: 1 (index 1)
    # FN: 1 (index 2)
    assert np.isclose(result["precision"], 0.5)
    assert np.isclose(result["recall"], 0.5)
    assert np.isclose(result["f1_score"], 0.5)


def test_compute_metrics_non_boolean_values():
    """Test that non-boolean values are cast to bool (treated as True if != 0)."""
    gt_mask = np.array([2, -5, 0])
    pred_mask = np.array([1, 0, 3])
    
    result = compute_metrics(gt_mask, pred_mask)
    
    # Converted to bool:
    # GT: [True, True, False]
    # Pred: [True, False, True]
    # TP: 1 (index 0)
    # FP: 1 (index 2)
    # FN: 1 (index 1)
    assert np.isclose(result["precision"], 0.5)
    assert np.isclose(result["recall"], 0.5)
    assert np.isclose(result["f1_score"], 0.5)