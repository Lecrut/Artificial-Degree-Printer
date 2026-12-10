import numpy as np
import pytest
from evaluation.metrics import (
    windows_to_binary,
    scores_to_flat,
    flags_to_binary,
    compute_f1,
    compute_precision,
    compute_recall,
    compute_auc,
    labels_to_binary,
)


class TestWindowsToBinary:
    def test_empty_windows_returns_zeros(self):
        result = windows_to_binary([], length=20, window=2)
        assert len(result) == 20
        assert all(v == 0 for v in result)

    def test_single_window_expanded(self):
        windows = [[5, 3, 0]]
        result = windows_to_binary(windows, length=20, window=2)
        assert len(result) == 20
        # region [5, 5+3-1]=[5,7] expanded by ±2 -> [3, 9]
        for i in range(3, 10):
            assert result[i] == 1, f"Expected 1 at index {i}"
        assert result[0] == 0
        assert result[2] == 0
        assert result[10] == 0

    def test_clamping_at_boundaries(self):
        windows = [[0, 3, 0]]
        result = windows_to_binary(windows, length=10, window=5)
        assert len(result) == 10
        # region [0,2] expanded ±5 -> clamped to [0, 7]
        assert result[0] == 1
        assert all(result[i] == 1 for i in range(8))
        assert result[8] == 0

    def test_overlapping_windows_idempotent(self):
        windows = [[3, 4, 0], [5, 4, 0]]
        result = windows_to_binary(windows, length=20, window=2)
        assert len(result) == 20
        # positions set to 1, not 2
        assert all(v in (0, 1) for v in result)

    def test_nonzero_count_with_anomaly(self):
        windows = [[10, 5, 0]]
        result = windows_to_binary(windows, length=30, window=2)
        assert sum(result) > 0


class TestScoresToFlat:
    def test_empty_scores_returns_zeros(self):
        result = scores_to_flat([], n_channels=3, length=10)
        assert len(result) == 10
        assert all(v == 0 for v in result)

    def test_channel_major_orientation(self):
        n_channels, length = 3, 5
        scores = [
            [1.0, 2.0, 3.0, 4.0, 5.0],
            [2.0, 2.0, 2.0, 2.0, 2.0],
            [3.0, 2.0, 1.0, 0.0, -1.0],
        ]
        result = scores_to_flat(scores, n_channels=n_channels, length=length)
        assert len(result) == length
        # channel-major: average across rows at each col
        expected = [(1.0 + 2.0 + 3.0) / 3.0,
                    (2.0 + 2.0 + 2.0) / 3.0,
                    (3.0 + 2.0 + 1.0) / 3.0,
                    (4.0 + 2.0 + 0.0) / 3.0,
                    (5.0 + 2.0 + (-1.0)) / 3.0]
        for i in range(length):
            assert abs(result[i] - expected[i]) < 1e-9

    def test_nonzero_output_for_positive_scores(self):
        n_channels, length = 2, 4
        scores = [
            [1.0, 1.0, 1.0, 1.0],
            [2.0, 2.0, 2.0, 2.0],
        ]
        result = scores_to_flat(scores, n_channels=n_channels, length=length)
        assert any(v > 0 for v in result)

    def test_average_computed_correctly(self):
        n_channels, length = 2, 3
        scores = [
            [1.0, 0.0, 3.0],
            [3.0, 0.0, 1.0],
        ]
        result = scores_to_flat(scores, n_channels=n_channels, length=length)
        assert abs(result[0] - 2.0) < 1e-9
        assert abs(result[1] - 0.0) < 1e-9
        assert abs(result[2] - 2.0) < 1e-9


class TestFlagsToBinary:
    def test_empty_flags_returns_zeros(self):
        result = flags_to_binary([], n_channels=3, length=10)
        assert len(result) == 10
        assert all(v == 0 for v in result)

    def test_channel_major_or_logic(self):
        n_channels, length = 3, 5
        flags = [
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 1],
            [0, 0, 0, 0, 0],
        ]
        result = flags_to_binary(flags, n_channels=n_channels, length=length)
        assert len(result) == length
        assert result == [0, 0, 1, 0, 1]

    def test_any_positive_gives_one(self):
        n_channels, length = 2, 4
        flags = [
            [0, 0, 0, 0],
            [0, 1, 0, 0],
        ]
        result = flags_to_binary(flags, n_channels=n_channels, length=length)
        assert result[1] == 1
        assert sum(result) == 1

    def test_all_zero_gives_all_zero(self):
        n_channels, length = 2, 3
        flags = [
            [0, 0, 0],
            [0, 0, 0],
        ]
        result = flags_to_binary(flags, n_channels=n_channels, length=length)
        assert all(v == 0 for v in result)


class TestComputeF1:
    def test_both_empty_returns_zero(self):
        assert compute_f1([], [], window=5) == 0.0

    def test_different_lengths_returns_zero(self):
        assert compute_f1([1, 0], [1, 0, 1], window=5) == 0.0

    def test_no_positives_returns_zero(self):
        predicted = [0, 0, 0, 0]
        ground_truth = [0, 0, 0, 0]
        assert compute_f1(predicted, ground_truth, window=2) == 0.0

    def test_perfect_detection(self):
        predicted = [0, 1, 1, 1, 0, 0, 0, 0]
        ground_truth = [0, 1, 1, 1, 0, 0, 0, 0]
        f1 = compute_f1(predicted, ground_truth, window=0)
        assert abs(f1 - 1.0) < 1e-9

    def test_partial_detection_in_range(self):
        predicted = [0, 0, 1, 0, 0, 0, 0, 0]
        ground_truth = [0, 0, 1, 1, 1, 0, 0, 0]
        f1 = compute_f1(predicted, ground_truth, window=0)
        assert 0.0 < f1 < 1.0


class TestComputePrecision:
    def test_empty_returns_zero(self):
        assert compute_precision([], [], window=5) == 0.0

    def test_different_lengths_returns_zero(self):
        assert compute_precision([1], [1, 0], window=5) == 0.0

    def test_no_predicted_positives_returns_zero(self):
        predicted = [0, 0, 0]
        ground_truth = [1, 1, 0]
        assert compute_precision(predicted, ground_truth, window=0) == 0.0

    def test_all_predicted_correct(self):
        predicted = [0, 1, 1, 0]
        ground_truth = [0, 1, 1, 0]
        p = compute_precision(predicted, ground_truth, window=0)
        assert abs(p - 1.0) < 1e-9

    def test_some_false_positives(self):
        predicted = [1, 1, 0, 0]
        ground_truth = [1, 0, 0, 0]
        p = compute_precision(predicted, ground_truth, window=0)
        assert 0.0 < p < 1.0


class TestComputeRecall:
    def test_empty_returns_zero(self):
        assert compute_recall([], [], window=5) == 0.0

    def test_different_lengths_returns_zero(self):
        assert compute_recall([1], [1, 0], window=5) == 0.0

    def test_no_ground_truth_positives_returns_zero(self):
        predicted = [1, 1, 0]
        ground_truth = [0, 0, 0]
        assert compute_recall(predicted, ground_truth, window=0) == 0.0

    def test_all_gt_detected(self):
        predicted = [0, 1, 1, 0]
        ground_truth = [0, 1, 1, 0]
        r = compute_recall(predicted, ground_truth, window=0)
        assert abs(r - 1.0) < 1e-9

    def test_partial_recall(self):
        predicted = [1, 0, 0, 0]
        ground_truth = [1, 1, 1, 0]
        r = compute_recall(predicted, ground_truth, window=0)
        assert 0.0 < r < 1.0


class TestComputeAuc:
    def test_empty_returns_zero(self):
        assert compute_auc([], [], window=5) == 0.0

    def test_different_lengths_returns_zero(self):
        assert compute_auc([0.5], [0, 1], window=5) == 0.0

    def test_perfect_separation(self):
        predicted_scores = [0.1, 0.9]
        ground_truth = [0, 1]
        auc = compute_auc(predicted_scores, ground_truth, window=0)
        assert abs(auc - 1.0) < 1e-9

    def test_reverse_separation(self):
        predicted_scores = [0.9, 0.1]
        ground_truth = [0, 1]
        auc = compute_auc(predicted_scores, ground_truth, window=0)
        assert abs(auc - 0.0) < 1e-9

    def test_auc_in_valid_range(self):
        predicted_scores = [0.3, 0.7, 0.2, 0.8, 0.5]
        ground_truth = [0, 1, 0, 1, 1]
        auc = compute_auc(predicted_scores, ground_truth, window=0)
        assert 0.0 <= auc <= 1.0

    def test_higher_scores_for_anomalies_gives_high_auc(self):
        predicted_scores = [0.1, 0.2, 0.8, 0.9]
        ground_truth = [0, 0, 1, 1]
        auc = compute_auc(predicted_scores, ground_truth, window=0)
        assert auc > 0.5


class TestLabelsToBinary:
    def test_empty_labels_and_truth(self):
        result = labels_to_binary([], [], window=5)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_returns_tuple_of_two(self):
        labels = [0, 1, 1, 0, 0]
        gt_windows = [[1, 2, 0]]
        result = labels_to_binary(labels, gt_windows, window=2)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_perfect_labels_detected(self):
        labels = [0, 1, 1, 0, 0]
        gt_windows = [[1, 2, 0]]
        pred_binary, gt_binary = labels_to_binary(labels, gt_windows, window=2)
        assert pred_binary is not None
        assert gt_binary is not None
        assert all(v in (0, 1) for v in pred_binary)
        assert all(v in (0, 1) for v in gt_binary)

    def test_gt_binary_has_nonzero_entries(self):
        labels = [0, 0, 0, 0, 0]
        gt_windows = [[2, 3, 0]]
        _, gt_binary = labels_to_binary(labels, gt_windows, window=1)
        assert sum(gt_binary) > 0

    def test_pred_binary_reflects_labels(self):
        labels = [0, 0, 1, 1, 0]
        gt_windows = [[2, 2, 0]]
        pred_binary, _ = labels_to_binary(labels, gt_windows, window=2)
        assert pred_binary[2] == 1
        assert pred_binary[3] == 1
        assert pred_binary[0] == 0

    def test_window_expansion_in_gt(self):
        labels = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0]
        gt_windows = [[4, 2, 0]]
        _, gt_binary = labels_to_binary(labels, gt_windows, window=2)
        # region [4,5] expanded ±2 -> [2,7]
        assert all(gt_binary[i] == 1 for i in range(2, 8))
        assert gt_binary[0] == 0
        assert gt_binary[1] == 0
