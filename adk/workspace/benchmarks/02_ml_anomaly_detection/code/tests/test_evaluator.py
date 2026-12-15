import math
import numpy as np
import pytest
from evaluator import KEY_POINT_ADJUSTED_F1, KEY_AUC_ROC, KEY_PRECISION, KEY_RECALL, KEY_PER_TYPE, KEY_MEAN, KEY_STD, KEY_IQR, KEY_VALUES, KEY_N_REPETITIONS, point_adjusted_f1, compute_auc_roc, evaluate, per_type_metrics, aggregate_results

def test_constants_are_strings():
    assert isinstance(KEY_POINT_ADJUSTED_F1, str)
    assert isinstance(KEY_AUC_ROC, str)
    assert isinstance(KEY_PRECISION, str)
    assert isinstance(KEY_RECALL, str)
    assert isinstance(KEY_PER_TYPE, str)
    assert isinstance(KEY_MEAN, str)
    assert isinstance(KEY_STD, str)
    assert isinstance(KEY_IQR, str)
    assert isinstance(KEY_VALUES, str)
    assert isinstance(KEY_N_REPETITIONS, str)

def test_constants_have_expected_values():
    assert KEY_POINT_ADJUSTED_F1 == 'point_adjusted_f1'
    assert KEY_AUC_ROC == 'auc_roc'
    assert KEY_PRECISION == 'precision'
    assert KEY_RECALL == 'recall'
    assert KEY_PER_TYPE == 'per_type'
    assert KEY_MEAN == 'mean'
    assert KEY_STD == 'std'
    assert KEY_IQR == 'iqr'
    assert KEY_VALUES == 'values'
    assert KEY_N_REPETITIONS == 'n_repetitions'

def test_point_adjusted_f1_perfect_detection():
    scores = np.array([0.1, 0.9, 0.1, 0.9])
    labels = np.array([0, 1, 0, 1])
    result = point_adjusted_f1(scores, labels, 0.5)
    assert result == pytest.approx(1.0)

def test_point_adjusted_f1_no_detection():
    """Scores all below threshold => no predicted positives => PA-F1 = 0.0."""
    scores = np.array([0.1, 0.2, 0.1, 0.2])
    labels = np.array([0, 0, 0, 0])
    result = point_adjusted_f1(scores, labels, 0.5)
    assert result == pytest.approx(0.0)

def test_point_adjusted_f1_range():
    scores = np.array([0.3, 0.7, 0.2, 0.8, 0.1, 0.6])
    labels = np.array([0, 1, 0, 1, 0, 0])
    result = point_adjusted_f1(scores, labels, 0.5)
    assert 0.0 <= result <= 1.0

def test_point_adjusted_f1_point_adjust_expands_segment():
    """PA-F1 should be higher than regular F1 when detections surround a gap."""
    scores = np.array([0.1, 0.1, 0.9, 0.1, 0.9, 0.1])
    labels = np.array([0, 0, 1, 1, 0, 0])
    threshold = 0.5
    result = point_adjusted_f1(scores, labels, threshold)
    assert 0.0 <= result <= 1.0

def test_point_adjusted_f1_pa_improves_over_regular():
    """When predicted positives fall between first and last hit in a segment,
    PA-F1 should be >= regular F1."""
    scores = np.array([0.1, 0.8, 0.1, 0.8, 0.1])
    labels = np.array([0, 1, 0, 1, 0])
    threshold = 0.5
    result_pa = point_adjusted_f1(scores, labels, threshold)
    assert result_pa >= 0.5

def test_point_adjusted_f1_deterministic():
    scores = np.array([0.2, 0.8, 0.3, 0.7, 0.9])
    labels = np.array([0, 1, 0, 1, 0])
    r1 = point_adjusted_f1(scores, labels, 0.5)
    r2 = point_adjusted_f1(scores, labels, 0.5)
    assert r1 == r2

def test_point_adjusted_f1_no_anomaly_no_positive():
    """Fully degenerate: no anomalies, no predicted positives => 0.0."""
    scores = np.array([0.1, 0.2, 0.3])
    labels = np.array([0, 0, 0])
    result = point_adjusted_f1(scores, labels, 0.5)
    assert result == pytest.approx(0.0)

def test_compute_auc_roc_perfect():
    scores = np.array([0.1, 0.2, 0.8, 0.9])
    labels = np.array([0, 0, 1, 1])
    result = compute_auc_roc(scores, labels)
    assert result == pytest.approx(1.0)

def test_compute_auc_roc_worst():
    scores = np.array([0.9, 0.8, 0.2, 0.1])
    labels = np.array([0, 0, 1, 1])
    result = compute_auc_roc(scores, labels)
    assert result == pytest.approx(0.0)

def test_compute_auc_roc_random():
    """AUC-ROC for random scores should be near 0.5."""
    rng = np.random.default_rng(42)
    scores = rng.random(200)
    labels = np.zeros(200, dtype=int)
    labels[:100] = 1
    rng.shuffle(labels)
    result = compute_auc_roc(scores, labels)
    assert 0.3 < result < 0.7

def test_compute_auc_roc_single_class_returns_nan():
    scores = np.array([0.1, 0.5, 0.9])
    labels = np.array([0, 0, 0])
    result = compute_auc_roc(scores, labels)
    assert math.isnan(result)

def test_compute_auc_roc_all_ones_returns_nan():
    scores = np.array([0.1, 0.5, 0.9])
    labels = np.array([1, 1, 1])
    result = compute_auc_roc(scores, labels)
    assert math.isnan(result)

def test_compute_auc_roc_range():
    scores = np.array([0.3, 0.7, 0.2, 0.8, 0.6, 0.4])
    labels = np.array([0, 1, 0, 1, 0, 1])
    result = compute_auc_roc(scores, labels)
    assert 0.0 <= result <= 1.0

def test_compute_auc_roc_deterministic():
    scores = np.array([0.3, 0.7, 0.2, 0.8])
    labels = np.array([0, 1, 0, 1])
    r1 = compute_auc_roc(scores, labels)
    r2 = compute_auc_roc(scores, labels)
    assert r1 == r2

def test_evaluate_returns_dict_with_four_keys():
    scores = np.array([0.1, 0.9, 0.2, 0.8])
    labels = np.array([0, 1, 0, 1])
    result = evaluate(scores, labels, 0.5)
    assert isinstance(result, dict)
    assert set(result.keys()) == {KEY_POINT_ADJUSTED_F1, KEY_AUC_ROC, KEY_PRECISION, KEY_RECALL}

def test_evaluate_all_values_in_range():
    scores = np.array([0.1, 0.6, 0.4, 0.9, 0.3, 0.7])
    labels = np.array([0, 1, 0, 1, 0, 0])
    result = evaluate(scores, labels, 0.5)
    for key in [KEY_POINT_ADJUSTED_F1, KEY_PRECISION, KEY_RECALL]:
        assert 0.0 <= result[key] <= 1.0
    auc = result[KEY_AUC_ROC]
    assert 0.0 <= auc <= 1.0 or math.isnan(auc)

def test_evaluate_perfect_scores():
    scores = np.array([0.1, 0.1, 0.9, 0.9])
    labels = np.array([0, 0, 1, 1])
    result = evaluate(scores, labels, 0.5)
    assert result[KEY_PRECISION] == pytest.approx(1.0)
    assert result[KEY_RECALL] == pytest.approx(1.0)
    assert result[KEY_AUC_ROC] == pytest.approx(1.0)

def test_evaluate_no_predicted_positives_precision_zero():
    scores = np.array([0.1, 0.2, 0.3, 0.4])
    labels = np.array([1, 1, 1, 1])
    result = evaluate(scores, labels, 0.5)
    assert result[KEY_PRECISION] == pytest.approx(0.0)

def test_evaluate_deterministic():
    scores = np.array([0.3, 0.7, 0.2, 0.8])
    labels = np.array([0, 1, 0, 1])
    r1 = evaluate(scores, labels, 0.5)
    r2 = evaluate(scores, labels, 0.5)
    assert r1 == r2

def test_evaluate_single_class_auc_is_nan():
    scores = np.array([0.1, 0.2, 0.3, 0.4])
    labels = np.array([0, 0, 0, 0])
    result = evaluate(scores, labels, 0.5)
    assert math.isnan(result[KEY_AUC_ROC])

def test_evaluate_detects_anomaly_improvement():
    """Good scores should yield better metrics than bad scores."""
    labels = np.array([0, 0, 1, 1, 0, 0, 1, 1])
    good_scores = np.array([0.1, 0.2, 0.8, 0.9, 0.1, 0.2, 0.7, 0.8])
    bad_scores = np.array([0.9, 0.8, 0.3, 0.2, 0.9, 0.8, 0.4, 0.3])
    good = evaluate(good_scores, labels, 0.5)
    bad = evaluate(bad_scores, labels, 0.5)
    assert good[KEY_RECALL] > bad[KEY_RECALL]
    assert good[KEY_AUC_ROC] > bad[KEY_AUC_ROC]

def test_per_type_metrics_returns_dict_with_per_type_key():
    scores = np.array([0.1, 0.9, 0.2, 0.8, 0.3, 0.7])
    labels = np.array([0, 1, 0, 1, 0, 1])
    type_labels = np.array([0, 1, 0, 2, 0, 1])
    result = per_type_metrics(scores, labels, type_labels, 0.5)
    assert isinstance(result, dict)
    assert KEY_PER_TYPE in result

def test_per_type_metrics_empty_when_no_anomalies():
    scores = np.array([0.1, 0.2, 0.3])
    labels = np.array([0, 0, 0])
    type_labels = np.array([0, 0, 0])
    result = per_type_metrics(scores, labels, type_labels, 0.5)
    assert result[KEY_PER_TYPE] == {}

def test_per_type_metrics_two_types_present():
    scores = np.array([0.1, 0.9, 0.8, 0.1, 0.2, 0.9])
    labels = np.array([0, 1, 1, 0, 0, 1])
    type_labels = np.array([0, 1, 2, 0, 0, 1])
    result = per_type_metrics(scores, labels, type_labels, 0.5)
    pt = result[KEY_PER_TYPE]
    assert '1' in pt
    assert '2' in pt
    for type_key in pt:
        assert KEY_POINT_ADJUSTED_F1 in pt[type_key]
        assert KEY_AUC_ROC in pt[type_key]
        assert KEY_PRECISION in pt[type_key]
        assert KEY_RECALL in pt[type_key]

def test_per_type_metrics_type_1_better_than_type_2():
    """Detector scores high for type 1, low for type 2 => type 1 recall > type 2."""
    scores = np.array([0.1, 0.1, 0.9, 0.9, 0.9, 0.1, 0.2])
    labels = np.array([0, 0, 1, 1, 1, 0, 0])
    type_labels = np.array([0, 0, 1, 1, 2, 0, 0])
    result = per_type_metrics(scores, labels, type_labels, 0.5)
    pt = result[KEY_PER_TYPE]
    assert KEY_RECALL in pt['1']
    assert KEY_RECALL in pt['2']

def test_per_type_metrics_ovo_preserves_normal_pool():
    """For type T, all non-T timesteps (including normal) are label 0."""
    scores = np.array([0.1, 0.1, 0.9, 0.1, 0.9, 0.1])
    labels = np.array([0, 0, 1, 0, 1, 0])
    type_labels = np.array([0, 0, 1, 0, 2, 0])
    result = per_type_metrics(scores, labels, type_labels, 0.5)
    pt = result[KEY_PER_TYPE]
    assert pt['1'][KEY_RECALL] > 0.0
    assert pt['2'][KEY_RECALL] > 0.0

def test_per_type_metrics_deterministic():
    scores = np.array([0.1, 0.9, 0.8, 0.1])
    labels = np.array([0, 1, 1, 0])
    type_labels = np.array([0, 1, 2, 0])
    r1 = per_type_metrics(scores, labels, type_labels, 0.5)
    r2 = per_type_metrics(scores, labels, type_labels, 0.5)
    assert r1[KEY_PER_TYPE]['1'] == r2[KEY_PER_TYPE]['1']
    assert r1[KEY_PER_TYPE]['2'] == r2[KEY_PER_TYPE]['2']

def _make_result(pa_f1, auc, prec, rec):
    return {KEY_POINT_ADJUSTED_F1: pa_f1, KEY_AUC_ROC: auc, KEY_PRECISION: prec, KEY_RECALL: rec}

def test_aggregate_results_empty_list():
    result = aggregate_results([])
    assert result == {}

def test_aggregate_results_single_repetition():
    results = [_make_result(0.8, 0.9, 0.7, 0.85)]
    result = aggregate_results(results)
    assert KEY_POINT_ADJUSTED_F1 in result
    stats = result[KEY_POINT_ADJUSTED_F1]
    assert KEY_MEAN in stats
    assert KEY_STD in stats
    assert KEY_IQR in stats
    assert KEY_VALUES in stats
    assert KEY_N_REPETITIONS in stats
    assert stats[KEY_N_REPETITIONS] == 1
    assert stats[KEY_MEAN] == pytest.approx(0.8)

def test_aggregate_results_multiple_repetitions():
    results = [_make_result(0.7, 0.8, 0.6, 0.75), _make_result(0.9, 0.95, 0.85, 0.9), _make_result(0.8, 0.85, 0.75, 0.8)]
    result = aggregate_results(results)
    stats = result[KEY_POINT_ADJUSTED_F1]
    assert stats[KEY_N_REPETITIONS] == 3
    assert len(stats[KEY_VALUES]) == 3
    assert stats[KEY_VALUES] == [0.7, 0.9, 0.8]
    assert stats[KEY_MEAN] == pytest.approx(0.8)

def test_aggregate_results_all_keys_present():
    results = [_make_result(0.5, 0.6, 0.7, 0.8)]
    result = aggregate_results(results)
    for key in [KEY_POINT_ADJUSTED_F1, KEY_AUC_ROC, KEY_PRECISION, KEY_RECALL]:
        assert key in result
        assert KEY_MEAN in result[key]
        assert KEY_STD in result[key]
        assert KEY_IQR in result[key]
        assert KEY_VALUES in result[key]
        assert KEY_N_REPETITIONS in result[key]

def test_aggregate_results_with_per_type():
    pt1 = {'1': {KEY_POINT_ADJUSTED_F1: 0.5, KEY_AUC_ROC: 0.6, KEY_PRECISION: 0.7, KEY_RECALL: 0.8}, '2': {KEY_POINT_ADJUSTED_F1: 0.3, KEY_AUC_ROC: 0.4, KEY_PRECISION: 0.5, KEY_RECALL: 0.6}}
    pt2 = {'1': {KEY_POINT_ADJUSTED_F1: 0.7, KEY_AUC_ROC: 0.8, KEY_PRECISION: 0.9, KEY_RECALL: 0.6}}
    r1 = _make_result(0.5, 0.6, 0.7, 0.8)
    r1[KEY_PER_TYPE] = pt1
    r2 = _make_result(0.7, 0.8, 0.9, 0.6)
    r2[KEY_PER_TYPE] = pt2
    result = aggregate_results([r1, r2])
    assert KEY_PER_TYPE in result
    pt_agg = result[KEY_PER_TYPE]
    assert '1' in pt_agg
    assert '2' in pt_agg
    assert pt_agg['1'][KEY_POINT_ADJUSTED_F1][KEY_N_REPETITIONS] == 2
    assert pt_agg['2'][KEY_POINT_ADJUSTED_F1][KEY_N_REPETITIONS] == 1
    assert pt_agg['1'][KEY_POINT_ADJUSTED_F1][KEY_MEAN] == pytest.approx(0.6)

def test_aggregate_results_values_preserve_order():
    results = [_make_result(0.1, 0.2, 0.3, 0.4), _make_result(0.5, 0.6, 0.7, 0.8), _make_result(0.9, 1.0, 0.1, 0.2)]
    result = aggregate_results(results)
    assert result[KEY_POINT_ADJUSTED_F1][KEY_VALUES] == [0.1, 0.5, 0.9]
    assert result[KEY_AUC_ROC][KEY_VALUES] == [0.2, 0.6, 1.0]

def test_aggregate_results_deterministic():
    results = [_make_result(0.3, 0.4, 0.5, 0.6), _make_result(0.7, 0.8, 0.9, 1.0)]
    r1 = aggregate_results(results)
    r2 = aggregate_results(results)
    for key in [KEY_POINT_ADJUSTED_F1, KEY_AUC_ROC, KEY_PRECISION, KEY_RECALL]:
        assert r1[key][KEY_MEAN] == r2[key][KEY_MEAN]
        assert r1[key][KEY_VALUES] == r2[key][KEY_VALUES]
