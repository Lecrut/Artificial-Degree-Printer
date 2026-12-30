"""Unit tests for data_generator module."""
import numpy as np
import pytest
from data_generator import generate_data, N_ANOMALY_TYPES, POINT_ANOMALY_MAGNITUDE_RANGE, CONTEXTUAL_ANOMALY_DURATION, COLLECTIVE_ANOMALY_MIN_CHANNELS, COLLECTIVE_ANOMALY_MAX_CHANNELS, COLLECTIVE_ANOMALY_DURATION


class TestConstants:
    """Tests for module-level constants."""

    def test_n_anomaly_types_value(self):
        """N_ANOMALY_TYPES should be 3 (point, contextual, collective)."""
        assert N_ANOMALY_TYPES == 3

    def test_point_anomaly_magnitude_range_type_and_values(self):
        """POINT_ANOMALY_MAGNITUDE_RANGE should be a tuple of two floats with first < second."""
        assert isinstance(POINT_ANOMALY_MAGNITUDE_RANGE, tuple)
        assert len(POINT_ANOMALY_MAGNITUDE_RANGE) == 2
        assert POINT_ANOMALY_MAGNITUDE_RANGE[0] < POINT_ANOMALY_MAGNITUDE_RANGE[1]
        assert all(isinstance(v, (int, float)) for v in POINT_ANOMALY_MAGNITUDE_RANGE)

    def test_contextual_anomaly_duration_positive(self):
        """CONTEXTUAL_ANOMALY_DURATION should be a positive integer."""
        assert isinstance(CONTEXTUAL_ANOMALY_DURATION, int)
        assert CONTEXTUAL_ANOMALY_DURATION > 0

    def test_collective_anomaly_channel_bounds(self):
        """COLLECTIVE_ANOMALY_MIN_CHANNELS <= COLLECTIVE_ANOMALY_MAX_CHANNELS, both positive."""
        assert isinstance(COLLECTIVE_ANOMALY_MIN_CHANNELS, int)
        assert isinstance(COLLECTIVE_ANOMALY_MAX_CHANNELS, int)
        assert COLLECTIVE_ANOMALY_MIN_CHANNELS > 0
        assert COLLECTIVE_ANOMALY_MAX_CHANNELS >= COLLECTIVE_ANOMALY_MIN_CHANNELS

    def test_collective_anomaly_duration_positive(self):
        """COLLECTIVE_ANOMALY_DURATION should be a positive integer."""
        assert isinstance(COLLECTIVE_ANOMALY_DURATION, int)
        assert COLLECTIVE_ANOMALY_DURATION > 0


class TestGenerateDataReturnTypes:
    """Tests for return types and shapes of generate_data."""

    def test_returns_tuple_of_two_arrays(self):
        """generate_data should return a 2-tuple of numpy arrays."""
        result = generate_data(n_channels=3, n_samples=100, anomaly_ratio=0.05, seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], np.ndarray)
        assert isinstance(result[1], np.ndarray)

    def test_data_shape(self):
        """data should have shape (n_samples, n_channels)."""
        n_ch, n_samp = 4, 200
        data, _ = generate_data(n_channels=n_ch, n_samples=n_samp, anomaly_ratio=0.05, seed=0)
        assert data.shape == (n_samp, n_ch)

    def test_ground_truth_shape(self):
        """ground_truth should have shape (n_samples,)."""
        n_samp = 150
        _, gt = generate_data(n_channels=2, n_samples=n_samp, anomaly_ratio=0.1, seed=1)
        assert gt.shape == (n_samp,)

    def test_data_dtype_float64(self):
        """data should be float64."""
        data, _ = generate_data(n_channels=2, n_samples=50, anomaly_ratio=0.05, seed=7)
        assert data.dtype == np.float64

    def test_ground_truth_dtype_integer(self):
        """ground_truth should be an integer type."""
        _, gt = generate_data(n_channels=2, n_samples=50, anomaly_ratio=0.05, seed=7)
        assert np.issubdtype(gt.dtype, np.integer)

    def test_ground_truth_binary_values(self):
        """ground_truth should contain only 0 and 1."""
        _, gt = generate_data(n_channels=3, n_samples=100, anomaly_ratio=0.1, seed=3)
        unique_vals = set(np.unique(gt))
        assert unique_vals.issubset({0, 1})


class TestGenerateDataDeterminism:
    """Tests for determinism of generate_data."""

    def test_same_seed_produces_identical_output(self):
        """Two calls with the same seed must produce identical data and ground_truth."""
        data1, gt1 = generate_data(n_channels=3, n_samples=100, anomaly_ratio=0.1, seed=123)
        data2, gt2 = generate_data(n_channels=3, n_samples=100, anomaly_ratio=0.1, seed=123)
        assert np.array_equal(data1, data2)
        assert np.array_equal(gt1, gt2)

    def test_different_seed_produces_different_output(self):
        """Two calls with different seeds should produce different data."""
        data1, _ = generate_data(n_channels=2, n_samples=100, anomaly_ratio=0.1, seed=10)
        data2, _ = generate_data(n_channels=2, n_samples=100, anomaly_ratio=0.1, seed=99)
        assert not np.array_equal(data1, data2)


class TestGenerateDataAnomalyInjection:
    """Tests that anomalies are actually injected and detectable."""

    def test_anomalies_injected_when_ratio_positive(self):
        """With anomaly_ratio > 0, ground_truth must have at least one 1."""
        _, gt = generate_data(n_channels=4, n_samples=200, anomaly_ratio=0.1, seed=55)
        assert np.sum(gt == 1) > 0

    def test_no_anomalies_when_ratio_zero(self):
        """With anomaly_ratio == 0, ground_truth must be all zeros."""
        _, gt = generate_data(n_channels=3, n_samples=100, anomaly_ratio=0.0, seed=42)
        assert np.all(gt == 0)

    def test_anomaly_count_approximately_matches_expected(self):
        """Number of flagged time-steps should be approximately anomaly_ratio * n_samples."""
        n_samp = 500
        ratio = 0.1
        _, gt = generate_data(n_channels=4, n_samples=n_samp, anomaly_ratio=ratio, seed=77)
        expected_n = max(1, round(ratio * n_samp))
        actual_anomalies = int(np.sum(gt == 1))
        assert actual_anomalies >= expected_n * 0.5
        assert actual_anomalies <= n_samp * 0.8

    def test_anomalous_time_steps_differ_from_baseline(self):
        """Injecting anomalies should create time-steps that stand out from normal data."""
        n_ch, n_samp = 3, 300
        ratio = 0.1
        data_with, gt_with = generate_data(n_channels=n_ch, n_samples=n_samp, anomaly_ratio=ratio, seed=88)
        data_without, _ = generate_data(n_channels=n_ch, n_samples=n_samp, anomaly_ratio=0.0, seed=88)
        anom_mask = gt_with == 1
        assert np.any(anom_mask), 'Expected some anomalies to be injected'
        max_z = 0.0
        for ch in range(n_ch):
            baseline_std = np.std(data_without[:, ch])
            if baseline_std > 1e-12:
                z_vals = np.abs((data_with[anom_mask, ch] - np.median(data_without[:, ch])) / baseline_std)
                ch_max = np.max(z_vals)
                if ch_max > max_z:
                    max_z = ch_max
        assert max_z > 1.5, f'Maximum z-score in anomalous time-steps is {max_z:.2f}, expected > 1.5'

    def test_anomaly_ratio_larger_more_flagged(self):
        """A higher anomaly_ratio should produce more flagged time-steps than a lower one."""
        n_samp = 500
        _, gt_low = generate_data(n_channels=3, n_samples=n_samp, anomaly_ratio=0.05, seed=42)
        _, gt_high = generate_data(n_channels=3, n_samples=n_samp, anomaly_ratio=0.2, seed=42)
        assert int(np.sum(gt_high == 1)) > int(np.sum(gt_low == 1))


class TestGenerateDataEdgeCases:
    """Tests for edge cases and parameter boundaries."""

    def test_single_channel(self):
        """Should work with n_channels=1."""
        data, gt = generate_data(n_channels=1, n_samples=50, anomaly_ratio=0.1, seed=5)
        assert data.shape == (50, 1)
        assert gt.shape == (50,)

    def test_small_n_samples(self):
        """Should work with a small number of samples."""
        data, gt = generate_data(n_channels=2, n_samples=10, anomaly_ratio=0.1, seed=3)
        assert data.shape == (10, 2)
        assert gt.shape == (10,)

    def test_many_channels(self):
        """Should work with a larger number of channels."""
        n_ch = 16
        data, gt = generate_data(n_channels=n_ch, n_samples=100, anomaly_ratio=0.05, seed=11)
        assert data.shape == (100, n_ch)

    def test_anomaly_ratio_one(self):
        """With anomaly_ratio=1.0, a large fraction of time-steps should be flagged."""
        _, gt = generate_data(n_channels=3, n_samples=200, anomaly_ratio=1.0, seed=22)
        flagged = int(np.sum(gt == 1))
        assert flagged >= 50

    def test_no_nans_or_infs(self):
        """Generated data should contain no NaN or Inf values."""
        data, gt = generate_data(n_channels=4, n_samples=200, anomaly_ratio=0.1, seed=33)
        assert not np.any(np.isnan(data))
        assert not np.any(np.isinf(data))

    def test_ground_truth_no_nans(self):
        """ground_truth should contain no NaN values."""
        _, gt = generate_data(n_channels=2, n_samples=100, anomaly_ratio=0.1, seed=44)
        assert not np.any(np.isnan(gt))
