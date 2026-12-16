import numpy as np
import pytest
from evaluator import compute_metrics, RECALL_TARGET


class TestConstants:
    """Verify declared constants exist and have correct types."""

    def test_recall_target_is_float(self):
        assert isinstance(RECALL_TARGET, float)
        assert RECALL_TARGET == 0.9


class TestComputeMetricsReturnType:
    """Verify the return type and keys of compute_metrics."""

    def test_returns_dict_with_expected_keys(self):
        y_true = np.array([False, False, True, True, False, False])
        y_pred = np.array([False, False, True, True, False, False])
        result = compute_metrics(y_true, y_pred, tolerance=1)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'precision_at_recall_90', 'f1_score', 'detection_rate'}

    def test_values_are_floats(self):
        y_true = np.array([False, True, False])
        y_pred = np.array([False, True, False])
        result = compute_metrics(y_true, y_pred, tolerance=1)
        for key in result:
            assert isinstance(result[key], float)

    def test_values_in_valid_ranges(self):
        rng = np.random.default_rng(42)
        y_true = (rng.random(50) > 0.85).astype(bool)
        y_pred = (rng.random(50) > 0.8).astype(bool)
        result = compute_metrics(y_true, y_pred, tolerance=2)
        assert 0.0 <= result['precision_at_recall_90'] <= 1.0
        assert 0.0 <= result['f1_score'] <= 1.0
        assert 0.0 <= result['detection_rate'] <= 1.0


class TestComputeMetricsPerfectDetection:
    """Positive test: perfect predictions yield high metrics."""

    def test_perfect_detection_gives_max_scores(self):
        y_true = np.array([False, False, True, True, True, False, False, False, False, False, False, True, True, False])
        y_pred = y_true.copy()
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 1.0
        assert result['f1_score'] == 1.0
        assert result['precision_at_recall_90'] == 1.0

    def test_perfect_detection_with_multiple_episodes(self):
        """Three distinct anomaly episodes, all perfectly detected."""
        y_true = np.array([False] * 5 + [True] * 3 + [False] * 5 + [True] * 2 + [False] * 5 + [True] * 4 + [False] * 3)
        y_pred = y_true.copy()
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 1.0
        assert result['f1_score'] == 1.0
        assert result['precision_at_recall_90'] == 1.0


class TestComputeMetricsZeroDetection:
    """Test that no detections gives zero scores."""

    def test_no_predictions_with_anomalies(self):
        y_true = np.array([False, False, True, True, False, False, False, False, False, True, False])
        y_pred = np.array([False] * 11)
        result = compute_metrics(y_true, y_pred, tolerance=1)
        assert result['detection_rate'] == 0.0
        assert result['f1_score'] == 0.0
        assert result['precision_at_recall_90'] == 0.0


class TestComputeMetricsEdgeCases:
    """Test documented edge cases."""

    def test_both_all_false_gives_zeros(self):
        y_true = np.array([False, False, False, False, False])
        y_pred = np.array([False, False, False, False, False])
        result = compute_metrics(y_true, y_pred, tolerance=2)
        assert result['precision_at_recall_90'] == 0.0
        assert result['f1_score'] == 0.0
        assert result['detection_rate'] == 0.0

    def test_empty_arrays_do_not_raise(self):
        y_true = np.array([], dtype=bool)
        y_pred = np.array([], dtype=bool)
        result = compute_metrics(y_true, y_pred, tolerance=1)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'precision_at_recall_90', 'f1_score', 'detection_rate'}

    def test_single_element_true_match(self):
        y_true = np.array([True])
        y_pred = np.array([True])
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 1.0

    def test_single_element_mismatch(self):
        y_true = np.array([True])
        y_pred = np.array([False])
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 0.0


class TestComputeMetricsTolerance:
    """Test that tolerance affects matching."""

    def test_offset_prediction_detected_within_tolerance(self):
        """Anomaly at index 5, prediction at index 7, tolerance=3 should match."""
        y_true = np.array([False] * 5 + [True] * 2 + [False] * 10)
        y_pred = np.array([False] * 7 + [True] * 1 + [False] * 10)
        result = compute_metrics(y_true, y_pred, tolerance=3)
        assert result['detection_rate'] == 1.0

    def test_offset_prediction_not_detected_outside_tolerance(self):
        """Anomaly at index 5, prediction at index 10, tolerance=2 should not match."""
        y_true = np.array([False] * 5 + [True] * 2 + [False] * 10)
        y_pred = np.array([False] * 10 + [True] * 1 + [False] * 5)
        result = compute_metrics(y_true, y_pred, tolerance=2)
        assert result['detection_rate'] == 0.0

    def test_zero_tolerance_requires_exact_onset(self):
        """With tolerance=0, onset must match exactly."""
        y_true = np.array([False] * 3 + [True] * 3 + [False] * 5)
        y_pred = np.array([False] * 4 + [True] * 3 + [False] * 5)
        result_with_tol = compute_metrics(y_true, y_pred, tolerance=1)
        result_without_tol = compute_metrics(y_true, y_pred, tolerance=0)
        assert result_with_tol['detection_rate'] == 1.0
        assert result_without_tol['detection_rate'] == 0.0


class TestComputeMetricsPartialDetection:
    """Positive test: partial detection yields intermediate detection_rate."""

    def test_half_episodes_detected(self):
        """Two anomaly episodes; only one is predicted correctly."""
        y_true = np.array([False] * 3 + [True] * 2 + [False] * 5 + [True] * 2 + [False] * 5)
        y_pred = np.array([False] * 3 + [True] * 2 + [False] * 12)
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 0.5
        expected_f1 = 2 * (1.0 * 0.5) / (1.0 + 0.5)
        assert np.isclose(result['f1_score'], expected_f1)

    def test_false_positive_included(self):
        """One correct detection plus one false positive."""
        y_true = np.array([False] * 4 + [True] * 2 + [False] * 10)
        y_pred = np.array([False] * 4 + [True] * 1 + [False] * 4 + [True] * 1 + [False] * 6)
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 1.0
        expected_f1 = 2 * (1.0 * 0.5) / (1.0 + 0.5)
        assert np.isclose(result['f1_score'], expected_f1)


class TestComputeMetricsRecallSweep:
    """Test that precision_at_recall_90 reflects the sweep logic."""

    def test_all_anomalies_detected_precision_at_recall_90_is_one(self):
        """When all anomalies are detected with no FPs, precision_at_recall_90 = 1.0."""
        n = 100
        y_true = np.zeros(n, dtype=bool)
        y_pred = np.zeros(n, dtype=bool)
        onsets = list(range(5, 95, 9))
        for pos in onsets:
            y_true[pos:pos + 2] = True
            y_pred[pos:pos + 2] = True
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['precision_at_recall_90'] == 1.0

    def test_precision_at_recall_90_decreases_with_false_positives(self):
        """Missed detections combined with FPs reduce precision_at_recall_90 below 1.

        With tolerance=0 the sweep sorts predicted onsets by absolute deviation
        from the nearest ground-truth onset. When too many true episodes are
        missed so that recall cannot reach 0.9, precision_at_recall_90 == 0.0.
        """
        n = 100
        y_true = np.zeros(n, dtype=bool)
        onsets_true = list(range(5, 95, 9))
        for pos in onsets_true:
            y_true[pos:pos + 2] = True
        y_pred = np.zeros(n, dtype=bool)
        detected_onsets = onsets_true[:4]
        for pos in detected_onsets:
            y_pred[pos:pos + 2] = True
        fp_positions = [0, 3, 12, 21, 30, 39, 48, 57, 66, 75, 84, 93]
        for pos in fp_positions:
            y_pred[pos:pos + 1] = True
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['precision_at_recall_90'] == 0.0
        assert result['precision_at_recall_90'] < 1.0
        assert result['detection_rate'] == 0.4


class TestComputeMetricsAllTrueDetectionRate:
    """Edge case: y_true is all-True."""

    def test_all_true_y_true_perfect_pred(self):
        y_true = np.array([True, True, True, True, True])
        y_pred = np.array([True, True, True, True, True])
        result = compute_metrics(y_true, y_pred, tolerance=0)
        assert result['detection_rate'] == 1.0
