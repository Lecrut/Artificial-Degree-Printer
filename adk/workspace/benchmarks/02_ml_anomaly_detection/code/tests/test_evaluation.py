import numpy as np
import pytest
from evaluation import compute_metrics


def test_default_prediction_threshold_is_0_5() -> None:
    """DEFAULT_PREDICTION_THRESHOLD must equal 0.5."""
    # With fixed threshold 0.5: pred>=0.5 -> 1, pred<0.5 -> 0.
    # preds [0.5, 0.1, 0.9] -> binarised [1, 0, 1]
    # truth [1, 0, 1] -> TP=2, FP=0, FN=0 -> f1=1.0
    # If threshold were > 0.5, 0.5 would become 0 -> FN, f1 != 1.0
    preds = np.array([0.5, 0.1, 0.9])
    truth = np.array([1, 0, 1])
    result = compute_metrics(preds, truth)
    assert result['f1_score'] == 1.0


def test_returned_dict_has_exactly_three_keys() -> None:
    """Returned dict must contain exactly f1_score, auc_roc, point_adjusted_f1."""
    preds = np.array([0.1, 0.9, 0.2, 0.8])
    truth = np.array([0, 1, 0, 1])
    result = compute_metrics(preds, truth)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'f1_score', 'auc_roc', 'point_adjusted_f1'}


def test_all_metric_values_are_floats_in_unit_interval() -> None:
    """All three metrics must be floats in [0, 1]."""
    preds = np.array([0.1, 0.6, 0.9, 0.2, 0.8, 0.3])
    truth = np.array([0, 0, 1, 0, 1, 0])
    result = compute_metrics(preds, truth)
    for key in ['f1_score', 'auc_roc', 'point_adjusted_f1']:
        val = result[key]
        assert isinstance(val, float), f'{key} is not float: {type(val)}'
        assert 0.0 <= val <= 1.0, f'{key} out of [0,1]: {val}'


def test_different_length_arrays_raise_value_error() -> None:
    """Mismatched array lengths must raise ValueError."""
    preds = np.array([0.1, 0.9, 0.5])
    truth = np.array([0, 1, 0, 1])
    with pytest.raises(ValueError):
        compute_metrics(preds, truth)


def test_all_zero_truth_with_all_below_threshold_f1_is_one() -> None:
    """When truth is all-0 and all predictions < threshold, f1_score == 1.0."""
    preds = np.array([0.1, 0.2, 0.3, 0.4])
    truth = np.zeros(4)
    result = compute_metrics(preds, truth)
    assert result['f1_score'] == 1.0


def test_all_zero_truth_with_some_above_threshold_f1_is_zero() -> None:
    """When truth is all-0 but predictions >= threshold exist, f1_score == 0.0."""
    preds = np.array([0.1, 0.7, 0.3])
    truth = np.zeros(3)
    result = compute_metrics(preds, truth)
    assert result['f1_score'] == 0.0


def test_all_one_truth_gives_auc_roc_equal_to_half() -> None:
    """When all ground_truth is 1 (single class), AUC-ROC == 0.5."""
    preds = np.array([0.9, 0.8, 0.7, 0.6])
    truth = np.ones(4)
    result = compute_metrics(preds, truth)
    assert result['auc_roc'] == 0.5


def test_perfect_binary_detection_metrics() -> None:
    """Perfect binary predictions must yield f1=1.0, auc=1.0, pa_f1=1.0."""
    preds = np.array([0, 0, 1, 1, 0, 0])
    truth = np.array([0, 0, 1, 1, 0, 0])
    result = compute_metrics(preds, truth)
    assert result['f1_score'] == 1.0
    assert result['auc_roc'] == 1.0
    assert result['point_adjusted_f1'] == 1.0


def test_continuous_scores_binarised_at_default_threshold() -> None:
    """Continuous scores are binarised at the fixed 0.5 threshold."""
    # preds: 0.1<0.5->0, 0.6>=0.5->1, 0.9>=0.5->1, 0.2<0.5->0, 0.8>=0.5->1, 0.3<0.5->0
    # binarised: [0, 1, 1, 0, 1, 0]
    # truth:      [0, 1, 1, 0, 1, 0]  -> exact match -> TP=3, FP=0, FN=0 -> f1=1.0
    preds = np.array([0.1, 0.6, 0.9, 0.2, 0.8, 0.3])
    truth = np.array([0, 1, 1, 0, 1, 0])
    result = compute_metrics(preds, truth)
    assert result['f1_score'] == 1.0


def test_fixed_threshold_binarises_at_half() -> None:
    """Predictions >= 0.5 are binarised as anomalies; predictions < 0.5 are not.

    Verifies that exactly 0.5 maps to anomaly (>= comparison).
    """
    preds = np.array([0.49, 0.5, 0.51, 0.3])
    truth = np.array([0, 1, 0, 0])
    result = compute_metrics(preds, truth)
    # pos0: pred=0.49<0.5 -> binarised 0, truth=0 -> TN
    # pos1: pred=0.5>=0.5 -> binarised 1, truth=1 -> TP
    # pos2: pred=0.51>=0.5 -> binarised 1, truth=0 -> FP
    # pos3: pred=0.3<0.5 -> binarised 0, truth=0 -> TN
    # TP=1, FP=1, FN=0 => f1 = 2*1/(2*1+1+0) = 2/3
    expected_f1 = 2.0 / 3.0
    assert abs(result['f1_score'] - expected_f1) < 1e-09


def test_perfect_scores_yield_auc_roc_equal_to_one() -> None:
    """When every anomaly score exceeds every normal score, AUC-ROC == 1.0."""
    preds = np.array([0.1, 0.2, 0.9, 0.95])
    truth = np.array([0, 0, 1, 1])
    result = compute_metrics(preds, truth)
    assert result['auc_roc'] == 1.0


def test_inverted_scores_yield_auc_roc_less_than_half() -> None:
    """When anomaly scores are inverted, AUC-ROC < 0.5."""
    preds = np.array([0.9, 0.8, 0.2, 0.1])
    truth = np.array([0, 0, 1, 1])
    result = compute_metrics(preds, truth)
    assert result['auc_roc'] < 0.5


def test_point_adjusted_f1_promotes_missed_anomaly_segment() -> None:
    """One detected point in a segment promotes the whole segment, raising pa_f1."""
    # preds: 0.0,0.0,0.8,0.0,0.0,0.0 -> binarised: [0,0,1,0,0,0]
    # truth: 0,0,1,1,1,0
    # Without PA: TP=1, FP=0, FN=2 -> f1=2*1/(2*1+0+2)=0.5
    # With PA: segment [2,3,4] has detection at pos2 -> promote all to 1
    # adjusted preds: [0,0,1,1,1,0] -> matches truth -> TP=3, FP=0, FN=0 -> pa_f1=1.0
    preds = np.array([0.0, 0.0, 0.8, 0.0, 0.0, 0.0])
    truth = np.array([0, 0, 1, 1, 1, 0])
    result = compute_metrics(preds, truth)
    assert result['point_adjusted_f1'] == 1.0
    assert result['f1_score'] == 0.5  # standard F1 without PA


def test_point_adjusted_f1_no_detection_in_anomaly_segment() -> None:
    """When no point in any anomaly segment is predicted, pa_f1 == f1_score == 0.0."""
    preds = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
    truth = np.array([0, 0, 1, 1, 1, 0])
    result = compute_metrics(preds, truth)
    assert result['point_adjusted_f1'] == 0.0
    assert result['f1_score'] == 0.0


def test_point_adjusted_f1_with_no_anomaly_in_truth() -> None:
    """When truth has no anomaly and no predictions, pa_f1 == 1.0."""
    preds = np.array([0.0, 0.0, 0.0])
    truth = np.zeros(3)
    result = compute_metrics(preds, truth)
    assert result['point_adjusted_f1'] == 1.0


def test_f1_score_reflects_actual_tp_fp_fn() -> None:
    """F1-score equals 2*TP / (2*TP + FP + FN) for known inputs."""
    preds = np.array([0, 0, 1, 0, 1, 0])
    truth = np.array([0, 1, 1, 1, 0, 1])
    result = compute_metrics(preds, truth)
    # Position-by-position (binary preds used as-is):
    # (pred=0, truth=0) -> TN
    # (pred=0, truth=1) -> FN
    # (pred=1, truth=1) -> TP
    # (pred=0, truth=1) -> FN
    # (pred=1, truth=0) -> FP
    # (pred=0, truth=1) -> FN
    # So TP=1, FP=1, FN=3
    tp = 1
    fp = 1
    fn = 3
    expected_f1 = 2.0 * tp / (2.0 * tp + fp + fn)
    assert abs(result['f1_score'] - expected_f1) < 1e-09


def test_auc_roc_matches_balanced_accuracy_for_binary_preds() -> None:
    """For binary predictions with tied ranks, Mann-Whitney U AUC equals balanced accuracy.

    The Mann-Whitney U statistic with average-rank tie handling on binary
    predictions yields AUC = 0.5 * (TPR + TNR), i.e. balanced accuracy.
    """
    preds = np.array([0, 1, 1, 0, 0, 1])
    truth = np.array([0, 1, 0, 0, 1, 1])
    result = compute_metrics(preds, truth)
    tp = np.sum((preds == 1) & (truth == 1))
    fn = np.sum((preds == 0) & (truth == 1))
    tn = np.sum((preds == 0) & (truth == 0))
    fp = np.sum((preds == 1) & (truth == 0))
    sens = tp / (tp + fn)
    spec = tn / (tn + fp)
    expected_auc = 0.5 * (sens + spec)
    assert abs(result['auc_roc'] - expected_auc) < 1e-09
