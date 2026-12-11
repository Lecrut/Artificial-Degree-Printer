import numpy as np
import pytest
from evaluation import aggregate_channel_labels, compute_precision_recall, compute_f1, compute_detection_delay, compute_all_metrics

class TestAggregateChannelLabels:

    def test_single_channel_single_anomaly(self):
        annotations = [{'channel': 0, 'start': 2, 'duration': 3}]
        result = aggregate_channel_labels(annotations, n_channels=1, n_samples=5)
        assert result == [0, 0, 1, 1, 1]

    def test_multi_channel_overlap(self):
        annotations = [{'channel': 0, 'start': 1, 'duration': 3}, {'channel': 1, 'start': 3, 'duration': 2}]
        result = aggregate_channel_labels(annotations, n_channels=2, n_samples=6)
        assert result == [0, 1, 1, 1, 1, 0]

    def test_empty_annotations_returns_zeros(self):
        result = aggregate_channel_labels([], n_channels=3, n_samples=7)
        assert result == [0, 0, 0, 0, 0, 0, 0]
        assert len(result) == 7

    def test_out_of_bounds_clipping(self):
        annotations = [{'channel': 0, 'start': -2, 'duration': 10}]
        result = aggregate_channel_labels(annotations, n_channels=1, n_samples=5)
        assert result == [1, 1, 1, 1, 1]

    def test_non_overlapping_channels(self):
        annotations = [{'channel': 0, 'start': 0, 'duration': 2}, {'channel': 1, 'start': 4, 'duration': 2}]
        result = aggregate_channel_labels(annotations, n_channels=2, n_samples=6)
        assert result == [1, 1, 0, 0, 1, 1]

    def test_positive_labels_produced(self):
        annotations = [{'channel': 0, 'start': 0, 'duration': 5}]
        result = aggregate_channel_labels(annotations, n_channels=1, n_samples=5)
        assert sum(result) == 5
        assert all((v in (0, 1) for v in result))

    def test_multi_channel_rowwise_max(self):
        annotations = [{'channel': 0, 'start': 1, 'duration': 2}, {'channel': 1, 'start': 2, 'duration': 1}]
        result = aggregate_channel_labels(annotations, n_channels=2, n_samples=4)
        assert result == [0, 1, 1, 0]

    def test_start_at_end_boundary(self):
        annotations = [{'channel': 0, 'start': 4, 'duration': 1}]
        result = aggregate_channel_labels(annotations, n_channels=1, n_samples=5)
        assert result == [0, 0, 0, 0, 1]

    def test_output_values_are_binary_ints(self):
        annotations = [{'channel': 0, 'start': 0, 'duration': 3}]
        result = aggregate_channel_labels(annotations, n_channels=2, n_samples=5)
        assert len(result) == 5
        for v in result:
            assert isinstance(v, int)
            assert v in (0, 1)

    def test_nonzero_labels_generated(self):
        annotations = [{'channel': 0, 'start': 1, 'duration': 2}]
        result = aggregate_channel_labels(annotations, n_channels=1, n_samples=5)
        assert sum(result) > 0

class TestComputePrecisionRecall:

    def test_perfect_detection(self):
        pred = [0, 1, 1, 0, 0]
        gt = [0, 1, 1, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(1.0)
        assert recall == pytest.approx(1.0)

    def test_all_predicted_correct_no_misses(self):
        pred = [0, 1, 1, 0, 0]
        gt = [0, 1, 1, 1, 1]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(1.0)
        assert recall == pytest.approx(0.5)

    def test_partial_precision(self):
        pred = [0, 1, 0, 0, 0]
        gt = [0, 1, 1, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(1.0)
        assert recall == pytest.approx(0.5)

    def test_false_positives_reduce_precision(self):
        pred = [1, 1, 0, 0, 0]
        gt = [0, 1, 0, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(0.5)
        assert recall == pytest.approx(1.0)

    def test_no_predicted_positives_gives_zero_precision(self):
        pred = [0, 0, 0, 0, 0]
        gt = [0, 1, 1, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(0.0)
        assert recall == pytest.approx(0.0)

    def test_no_true_positives_gives_zero_recall(self):
        pred = [0, 1, 0, 0, 0]
        gt = [0, 0, 0, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(0.0)
        assert recall == pytest.approx(0.0)

    def test_empty_lists(self):
        precision, recall = compute_precision_recall([], [])
        assert precision == pytest.approx(0.0)
        assert recall == pytest.approx(0.0)

    def test_positive_nonzero_metrics(self):
        pred = [0, 1, 1, 0, 0]
        gt = [0, 1, 0, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(0.5)
        assert recall == pytest.approx(1.0)

    def test_partial_overlap_computed_correctly(self):
        pred = [1, 1, 1, 0, 0]
        gt = [0, 1, 0, 1, 0]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(1.0 / 3.0)
        assert recall == pytest.approx(0.5)

    def test_both_all_ones(self):
        pred = [1, 1, 1]
        gt = [1, 1, 1]
        precision, recall = compute_precision_recall(pred, gt)
        assert precision == pytest.approx(1.0)
        assert recall == pytest.approx(1.0)

class TestComputeF1:

    def test_perfect_detection(self):
        pred = [0, 1, 1, 0, 0]
        gt = [0, 1, 1, 0, 0]
        f1 = compute_f1(pred, gt)
        assert f1 == pytest.approx(1.0)

    def test_f1_is_harmonic_mean(self):
        pred = [1, 1, 1, 0, 0]
        gt = [0, 1, 0, 1, 0]
        f1 = compute_f1(pred, gt)
        expected = 0.4
        assert f1 == pytest.approx(expected)

    def test_zero_when_no_overlap(self):
        pred = [0, 0, 1, 0, 0]
        gt = [0, 1, 0, 0, 0]
        f1 = compute_f1(pred, gt)
        assert f1 == pytest.approx(0.0)

    def test_empty_lists(self):
        f1 = compute_f1([], [])
        assert f1 == pytest.approx(0.0)

    def test_positive_f1(self):
        pred = [0, 1, 1, 1, 0]
        gt = [0, 1, 1, 0, 0]
        f1 = compute_f1(pred, gt)
        assert f1 == pytest.approx(0.8)

    def test_f1_symmetric_with_precision_recall(self):
        pred = [1, 1, 0, 0, 0]
        gt = [0, 1, 1, 0, 0]
        precision, recall = compute_precision_recall(pred, gt)
        f1 = compute_f1(pred, gt)
        assert precision == pytest.approx(0.5)
        assert recall == pytest.approx(0.5)
        assert f1 == pytest.approx(0.5)

class TestComputeDetectionDelay:

    def test_exact_match_zero_delay(self):
        delay = compute_detection_delay([5, 10], [5, 10])
        assert delay == pytest.approx(0.0)

    def test_nonzero_delay(self):
        delay = compute_detection_delay([6, 11], [5, 10])
        assert delay == pytest.approx(1.0)

    def test_empty_predicted_starts(self):
        delay = compute_detection_delay([], [5, 10])
        assert delay == pytest.approx(0.0)

    def test_empty_true_starts(self):
        delay = compute_detection_delay([5, 10], [])
        assert delay == pytest.approx(0.0)

    def test_positive_delay(self):
        delay = compute_detection_delay([10], [5])
        assert delay == pytest.approx(5.0)

    def test_greedy_nearest_matching(self):
        delay = compute_detection_delay([3], [1, 5])
        assert delay == pytest.approx(2.0)

    def test_multiple_matches_averaged(self):
        delay = compute_detection_delay([3, 10], [1, 8])
        assert delay == pytest.approx(2.0)

    def test_early_detection_gives_positive_delay(self):
        delay = compute_detection_delay([2], [5])
        assert delay == pytest.approx(3.0)

    def test_delay_is_nonnegative(self):
        delay = compute_detection_delay([100], [50])
        assert delay >= 0.0
        assert delay == pytest.approx(50.0)

class TestComputeAllMetrics:

    def test_perfect_detection(self):
        labels = [0, 0, 1, 1, 1, 0, 0]
        result = compute_all_metrics(labels, labels)
        assert set(result.keys()) == {'precision', 'recall', 'f1_score', 'detection_delay'}
        assert result['precision'] == pytest.approx(1.0)
        assert result['recall'] == pytest.approx(1.0)
        assert result['f1_score'] == pytest.approx(1.0)
        assert result['detection_delay'] == pytest.approx(0.0)

    def test_positive_metrics(self):
        pred = [0, 1, 1, 1, 0]
        gt = [0, 1, 1, 0, 0]
        result = compute_all_metrics(pred, gt)
        assert result['precision'] > 0.0
        assert result['recall'] > 0.0
        assert result['f1_score'] > 0.0

    def test_empty_inputs(self):
        result = compute_all_metrics([], [])
        assert set(result.keys()) == {'precision', 'recall', 'f1_score', 'detection_delay'}
        for key in result:
            assert result[key] == pytest.approx(0.0)

    def test_detection_delay_from_transition(self):
        pred = [0, 0, 1, 1, 0, 0]
        gt = [0, 0, 0, 1, 1, 0]
        result = compute_all_metrics(pred, gt)
        assert result['detection_delay'] == pytest.approx(1.0)

    def test_no_anomalies_in_labels(self):
        result = compute_all_metrics([0, 0, 0], [0, 0, 0])
        assert result['precision'] == pytest.approx(0.0)
        assert result['recall'] == pytest.approx(0.0)
        assert result['f1_score'] == pytest.approx(0.0)
        assert result['detection_delay'] == pytest.approx(0.0)

    def test_nonzero_f1_score(self):
        pred = [1, 1, 0]
        gt = [0, 1, 1]
        result = compute_all_metrics(pred, gt)
        assert result['f1_score'] > 0.0
        assert result['f1_score'] == pytest.approx(0.5)

    def test_detection_delay_positive_when_shifted(self):
        pred = [0, 0, 1, 1, 0]
        gt = [0, 0, 0, 0, 1]
        result = compute_all_metrics(pred, gt)
        assert result['detection_delay'] == pytest.approx(2.0)

    def test_keys_exactly_four(self):
        pred = [0, 1, 0]
        gt = [1, 1, 0]
        result = compute_all_metrics(pred, gt)
        assert len(result) == 4
        assert 'precision' in result
        assert 'recall' in result
        assert 'f1_score' in result
        assert 'detection_delay' in result
