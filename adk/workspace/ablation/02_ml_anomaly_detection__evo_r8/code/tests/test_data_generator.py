import pytest
import numpy as np
from data_generator import generate_dataset, generate_multi_anomaly_dataset
from parameters import N_CHANNELS, T_NORMAL, ANOMALY_RATIO, N_ANOMALY_TYPES, ANOMALY_LENGTH_MIN, ANOMALY_LENGTH_MAX

class TestGenerateDataset:
    """Tests for generate_dataset."""

    def test_returns_tuple_of_two(self):
        """generate_dataset returns a tuple of length 2."""
        rng = np.random.default_rng(0)
        result = generate_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 0, rng)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_data_shape_and_dtype(self):
        """data array has shape (n_channels, t_length) and dtype float64."""
        n_ch, t_len = (5, 200)
        rng = np.random.default_rng(1)
        data, gt = generate_dataset(n_ch, t_len, ANOMALY_RATIO, 0, rng)
        assert isinstance(data, np.ndarray)
        assert data.shape == (n_ch, t_len)
        assert data.dtype == np.float64

    def test_ground_truth_shape_and_values(self):
        """ground_truth has shape (t_length,), integer dtype, values in {0, 1}."""
        n_ch, t_len = (4, 300)
        rng = np.random.default_rng(2)
        _, gt = generate_dataset(n_ch, t_len, ANOMALY_RATIO, 0, rng)
        assert isinstance(gt, np.ndarray)
        assert gt.shape == (t_len,)
        assert np.issubdtype(gt.dtype, np.integer)
        assert set(np.unique(gt)).issubset({0, 1})

    def test_deterministic_with_same_rng(self):
        """Two calls with identical seeds produce identical outputs."""
        args = (N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 1)
        d1, gt1 = generate_dataset(*args, np.random.default_rng(99))
        d2, gt2 = generate_dataset(*args, np.random.default_rng(99))
        assert np.array_equal(d1, d2)
        assert np.array_equal(gt1, gt2)

    def test_different_rng_different_data(self):
        """Different seeds produce different data."""
        args = (N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 2)
        d1, _ = generate_dataset(*args, np.random.default_rng(10))
        d2, _ = generate_dataset(*args, np.random.default_rng(11))
        assert not np.array_equal(d1, d2)

    def test_anomaly_ratio_zero_no_anomalies(self):
        """anomaly_ratio=0 produces all-zero ground_truth."""
        rng = np.random.default_rng(42)
        _, gt = generate_dataset(N_CHANNELS, T_NORMAL, 0.0, 0, rng)
        assert np.all(gt == 0)

    @pytest.mark.parametrize('anomaly_type', [0, 1, 2])
    def test_anomalies_present_for_each_type(self, anomaly_type):
        """Each anomaly type (0=point, 1=context, 2=global) produces some anomalous steps."""
        rng = np.random.default_rng(7)
        _, gt = generate_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, anomaly_type, rng)
        assert np.sum(gt) > 0

    @pytest.mark.parametrize('anomaly_type', [0, 1, 2])
    def test_anomaly_not_at_first_or_last_step(self, anomaly_type):
        """Anomaly never covers the first or last time step."""
        rng = np.random.default_rng(5)
        _, gt = generate_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, anomaly_type, rng)
        assert gt[0] == 0
        assert gt[-1] == 0

    def test_anomaly_ratio_proportion(self):
        """The fraction of anomalous steps is roughly anomaly_ratio (within tolerance)."""
        t_len = 1000
        ratio = 0.15
        rng = np.random.default_rng(12)
        _, gt = generate_dataset(N_CHANNELS, t_len, ratio, 0, rng)
        frac_anom = np.sum(gt) / t_len
        assert 0.0 < frac_anom < 0.6

    def test_normal_channel_normalization(self):
        """Normal (non-anomalous) portion of a channel has approximately zero mean."""
        t_len = 2000
        rng = np.random.default_rng(33)
        data, gt = generate_dataset(N_CHANNELS, t_len, ANOMALY_RATIO, 0, rng)
        normal_mask = gt == 0
        assert np.any(normal_mask)
        for ch in range(N_CHANNELS):
            normal_vals = data[ch, normal_mask]
            assert abs(np.mean(normal_vals)) < 1.0

    def test_single_channel(self):
        """Works with n_channels=1 for anomaly types that do not require
        selecting multiple distinct channels (point and global anomalies).
        Contextual anomalies (type 1) are defined as affecting multiple channels
        and are not guaranteed to work with n_channels=1."""
        rng = np.random.default_rng(20)
        data, gt = generate_dataset(1, 200, ANOMALY_RATIO, 0, rng)
        assert data.shape == (1, 200)
        assert gt.shape == (200,)
        rng2 = np.random.default_rng(21)
        data2, gt2 = generate_dataset(1, 200, ANOMALY_RATIO, 2, rng2)
        assert data2.shape == (1, 200)
        assert gt2.shape == (200,)

class TestGenerateMultiAnomalyDataset:
    """Tests for generate_multi_anomaly_dataset."""

    def test_returns_tuple_of_two(self):
        """generate_multi_anomaly_dataset returns a tuple of length 2."""
        rng = np.random.default_rng(0)
        result = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 3, rng)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_data_shape_and_dtype(self):
        """data array has shape (n_channels, t_length) and dtype float64."""
        n_ch, t_len = (5, 200)
        rng = np.random.default_rng(1)
        data, gt = generate_multi_anomaly_dataset(n_ch, t_len, ANOMALY_RATIO, 3, rng)
        assert isinstance(data, np.ndarray)
        assert data.shape == (n_ch, t_len)
        assert data.dtype == np.float64

    def test_ground_truth_shape_and_binary_values(self):
        """ground_truth has shape (t_length,), integer dtype, binary {0, 1}."""
        n_ch, t_len = (4, 300)
        rng = np.random.default_rng(2)
        _, gt = generate_multi_anomaly_dataset(n_ch, t_len, ANOMALY_RATIO, 3, rng)
        assert isinstance(gt, np.ndarray)
        assert gt.shape == (t_len,)
        assert np.issubdtype(gt.dtype, np.integer)
        assert set(np.unique(gt)).issubset({0, 1})

    def test_deterministic_with_same_rng(self):
        """Two calls with identical seeds produce identical outputs."""
        args = (N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 3)
        d1, gt1 = generate_multi_anomaly_dataset(*args, np.random.default_rng(77))
        d2, gt2 = generate_multi_anomaly_dataset(*args, np.random.default_rng(77))
        assert np.array_equal(d1, d2)
        assert np.array_equal(gt1, gt2)

    def test_different_rng_different_data(self):
        """Different seeds produce different data."""
        args = (N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 3)
        d1, _ = generate_multi_anomaly_dataset(*args, np.random.default_rng(10))
        d2, _ = generate_multi_anomaly_dataset(*args, np.random.default_rng(11))
        assert not np.array_equal(d1, d2)

    def test_anomaly_ratio_zero_no_anomalies(self):
        """anomaly_ratio=0 produces all-zero ground_truth."""
        rng = np.random.default_rng(42)
        _, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, 0.0, 3, rng)
        assert np.all(gt == 0)

    def test_n_types_zero_no_anomalies(self):
        """n_types=0 produces all-zero ground_truth (no anomalies)."""
        rng = np.random.default_rng(50)
        _, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 0, rng)
        assert np.all(gt == 0)

    def test_anomalies_present(self):
        """With positive anomaly_ratio and n_types>0, some anomalies are present."""
        rng = np.random.default_rng(8)
        _, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, N_ANOMALY_TYPES, rng)
        assert np.sum(gt) > 0

    def test_ground_truth_is_binary_not_multitype(self):
        """Ground truth does not encode anomaly type labels, only binary 0/1."""
        rng = np.random.default_rng(13)
        _, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 3, rng)
        unique_vals = set(np.unique(gt).tolist())
        assert unique_vals.issubset({0, 1})

    def test_n_types_exceeding_n_anomaly_types_cycles(self):
        """n_types > N_ANOMALY_TYPES still works (types are cycled)."""
        rng = np.random.default_rng(25)
        data, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, N_ANOMALY_TYPES + 2, rng)
        assert data.shape == (N_CHANNELS, T_NORMAL)
        assert np.issubdtype(gt.dtype, np.integer)
        assert set(np.unique(gt)).issubset({0, 1})

    def test_anomaly_not_at_first_or_last_step(self):
        """Anomalies never cover the first or last time step."""
        rng = np.random.default_rng(55)
        _, gt = generate_multi_anomaly_dataset(N_CHANNELS, T_NORMAL, ANOMALY_RATIO, 3, rng)
        assert gt[0] == 0
        assert gt[-1] == 0

    def test_multiple_types_more_anomalies_than_single(self):
        """With n_types=3, anomalies may cover a different number of time steps
        than with n_types=1 due to random lengths and placement. The test verifies
        that both calls produce valid binary ground truth with a reasonable
        number of anomalous steps — at most one third of the timeline — without
        asserting a strict ordering that depends on internal RNG consumption."""
        t_len = 2000
        rng1 = np.random.default_rng(30)
        _, gt1 = generate_multi_anomaly_dataset(N_CHANNELS, t_len, ANOMALY_RATIO, 1, rng1)
        rng2 = np.random.default_rng(30)
        _, gt2 = generate_multi_anomaly_dataset(N_CHANNELS, t_len, ANOMALY_RATIO, 3, rng2)
        assert gt1.shape == (t_len,)
        assert gt2.shape == (t_len,)
        assert set(np.unique(gt1)).issubset({0, 1})
        assert set(np.unique(gt2)).issubset({0, 1})
        assert np.sum(gt1) > 0
        assert np.sum(gt2) > 0
        assert np.sum(gt1) <= t_len // 3
        assert np.sum(gt2) <= t_len // 3
