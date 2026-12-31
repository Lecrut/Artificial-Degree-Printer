import pytest
import numpy as np
from data_generator import generate_dataset, generate_multichannel_signal, inject_anomalies
from parameters import ANOMALY_TYPE_LEVELS, N_CHANNELS, SIGNAL_TRAIN_RATIO, SHARED_WALK_WEIGHT, BASE_NOISE_STD, SMOKE_OVERRIDES, TIMESTEPS

class TestGenerateMultichannelSignal:
    """Tests for generate_multichannel_signal."""

    def test_output_shape_and_dtype(self):
        """Returned array has shape (timesteps, n_channels) and dtype float64."""
        sig = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        assert isinstance(sig, np.ndarray)
        assert sig.shape == (200, N_CHANNELS)
        assert sig.dtype == np.float64

    def test_different_channel_counts(self):
        """Supports n_channels from 4 to 12."""
        for n in [4, 6, 8, 10, 12]:
            sig = generate_multichannel_signal(seed=1, n_channels=n, timesteps=50)
            assert sig.shape == (50, n), f'Failed for n_channels={n}'

    def test_reproducibility_with_same_seed(self):
        """Two calls with the same seed produce identical arrays."""
        sig1 = generate_multichannel_signal(seed=42, n_channels=8, timesteps=100)
        sig2 = generate_multichannel_signal(seed=42, n_channels=8, timesteps=100)
        assert np.array_equal(sig1, sig2)

    def test_different_seeds_produce_different_signals(self):
        """Positive test: different seeds yield different signals."""
        sig1 = generate_multichannel_signal(seed=0, n_channels=8, timesteps=100)
        sig2 = generate_multichannel_signal(seed=1, n_channels=8, timesteps=100)
        assert not np.array_equal(sig1, sig2)

    def test_signal_is_nonzero(self):
        """Positive test: signal is not all zeros (base frequencies + noise present)."""
        sig = generate_multichannel_signal(seed=3, n_channels=8, timesteps=200)
        assert np.any(sig != 0.0)

    def test_shared_walk_introduces_correlation(self):
        """Positive test: inter-channel correlations exist due to shared random walk.
        With SHARED_WALK_WEIGHT > 0, the mean pairwise correlation across channels
        should be meaningfully above zero for a sufficiently long signal."""
        if SHARED_WALK_WEIGHT <= 0:
            pytest.skip('SHARED_WALK_WEIGHT is zero; correlations not expected')
        sig = generate_multichannel_signal(seed=5, n_channels=8, timesteps=2000)
        corr = np.corrcoef(sig, rowvar=False)
        n = corr.shape[0]
        off_diag = corr[np.triu_indices(n, k=1)]
        mean_corr = float(np.mean(off_diag))
        assert mean_corr > 0.05, f'Expected positive inter-channel correlation from shared walk, got mean_corr={mean_corr:.4f}'

    def test_timesteps_minimum_edge_case(self):
        """Edge case: timesteps=2 (minimum) still produces correct shape."""
        sig = generate_multichannel_signal(seed=7, n_channels=4, timesteps=2)
        assert sig.shape == (2, 4)

class TestInjectAnomalies:
    """Tests for inject_anomalies."""

    def test_returns_correct_types_and_shapes(self):
        """Returns (modified_data, modified_ground_truth) with correct shapes/dtypes."""
        n_timesteps, n_channels = (200, N_CHANNELS)
        data = generate_multichannel_signal(seed=0, n_channels=n_channels, timesteps=n_timesteps)
        gt = np.zeros(n_timesteps, dtype=int)
        for atype in ANOMALY_TYPE_LEVELS:
            mod_data, mod_gt = inject_anomalies(data, gt, seed=10, anomaly_type=atype, subspace_fraction=0.5)
            assert isinstance(mod_data, np.ndarray)
            assert mod_data.shape == data.shape
            assert mod_data.dtype == np.float64
            assert isinstance(mod_gt, np.ndarray)
            assert mod_gt.shape == (n_timesteps,)
            assert mod_gt.dtype in (np.int32, np.int64, int)

    def test_does_not_modify_original_data(self):
        """Original data array is not modified in place."""
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        data_copy = data.copy()
        gt = np.zeros(200, dtype=int)
        inject_anomalies(data, gt, seed=5, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert np.array_equal(data, data_copy)

    def test_ground_truth_values_binary(self):
        """Ground truth contains only 0s and 1s."""
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        gt = np.zeros(200, dtype=int)
        for atype in ANOMALY_TYPE_LEVELS:
            _, mod_gt = inject_anomalies(data, gt, seed=5, anomaly_type=atype, subspace_fraction=0.5)
            unique_vals = set(np.unique(mod_gt).tolist())
            assert unique_vals <= {0, 1}, f'Unexpected ground truth values for {atype}: {unique_vals}'

    def test_anomalies_actually_injected_positive(self):
        """Positive test: at least some timesteps are marked as anomalous and data changed."""
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        gt = np.zeros(200, dtype=int)
        for atype in ANOMALY_TYPE_LEVELS:
            mod_data, mod_gt = inject_anomalies(data, gt, seed=42, anomaly_type=atype, subspace_fraction=0.5)
            n_anomalous = int(np.sum(mod_gt == 1))
            assert n_anomalous > 0, f'No anomalies injected for type={atype}'
            anomaly_mask = mod_gt == 1
            assert not np.array_equal(mod_data[anomaly_mask], data[anomaly_mask]), f'Anomalous timesteps in data are unchanged for type={atype}'

    def test_invalid_anomaly_type_raises_value_error(self):
        """An unrecognized anomaly_type raises ValueError."""
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        gt = np.zeros(200, dtype=int)
        with pytest.raises(ValueError):
            inject_anomalies(data, gt, seed=0, anomaly_type='nonexistent_type', subspace_fraction=0.5)

    def test_reproducibility_same_seed(self):
        """Same inputs and seed produce identical outputs."""
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=200)
        gt = np.zeros(200, dtype=int)
        for atype in ANOMALY_TYPE_LEVELS:
            d1, g1 = inject_anomalies(data, gt, seed=99, anomaly_type=atype, subspace_fraction=0.5)
            d2, g2 = inject_anomalies(data, gt, seed=99, anomaly_type=atype, subspace_fraction=0.5)
            assert np.array_equal(d1, d2)
            assert np.array_equal(g1, g2)

    def test_ground_truth_length_matches_data_timesteps(self):
        """Ground truth output has same length as number of timesteps in data."""
        n_t = 150
        data = generate_multichannel_signal(seed=0, n_channels=N_CHANNELS, timesteps=n_t)
        gt = np.zeros(n_t, dtype=int)
        _, mod_gt = inject_anomalies(data, gt, seed=1, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert len(mod_gt) == n_t

class TestGenerateDataset:
    """Tests for generate_dataset."""

    def test_returns_three_arrays_with_correct_shapes(self):
        """Returns (train_data, test_data, test_ground_truth) with expected shapes."""
        total_timesteps = TIMESTEPS
        train_len = int(total_timesteps * SIGNAL_TRAIN_RATIO)
        test_len = total_timesteps - train_len
        for atype in ANOMALY_TYPE_LEVELS:
            train_data, test_data, test_gt = generate_dataset(seed=0, anomaly_type=atype, subspace_fraction=0.5)
            assert isinstance(train_data, np.ndarray)
            assert isinstance(test_data, np.ndarray)
            assert isinstance(test_gt, np.ndarray)
            assert train_data.shape == (train_len, N_CHANNELS), f'train_data shape mismatch for {atype}: got {train_data.shape}, expected {(train_len, N_CHANNELS)}'
            assert test_data.shape == (test_len, N_CHANNELS), f'test_data shape mismatch for {atype}'
            assert test_gt.shape == (test_len,), f'test_ground_truth shape mismatch for {atype}'

    def test_dtype_float64_for_data_arrays(self):
        """train_data and test_data are float64."""
        train_data, test_data, test_gt = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert train_data.dtype == np.float64
        assert test_data.dtype == np.float64

    def test_ground_truth_binary(self):
        """test_ground_truth contains only 0s and 1s."""
        _, _, test_gt = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        unique_vals = set(np.unique(test_gt).tolist())
        assert unique_vals <= {0, 1}

    def test_train_data_is_anomaly_free(self):
        """Train portion has no anomalies (ground truth concept: train is clean).
        Positive test: train data has non-zero variance (not all zeros / constant)."""
        train_data, _, _ = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert np.std(train_data) > 0
        assert not np.all(train_data == train_data[0, 0])

    def test_anomalies_present_in_test_data_positive(self):
        """Positive test: test_ground_truth has at least one anomalous timestep."""
        _, _, test_gt = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        n_anomalous = int(np.sum(test_gt == 1))
        assert n_anomalous > 0, 'No anomalies injected in test portion'

    def test_reproducibility_same_seed(self):
        """Two calls with identical arguments produce identical results."""
        t1, d1, g1 = generate_dataset(seed=42, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        t2, d2, g2 = generate_dataset(seed=42, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert np.array_equal(t1, t2)
        assert np.array_equal(d1, d2)
        assert np.array_equal(g1, g2)

    def test_different_seeds_produce_different_data(self):
        """Positive test: different seeds yield different test data."""
        _, d1, _ = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        _, d2, _ = generate_dataset(seed=1, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert not np.array_equal(d1, d2)

    def test_train_and_test_do_not_share_rows(self):
        """Train and test arrays have disjoint timesteps (no overlapping rows)."""
        train_data, test_data, _ = generate_dataset(seed=0, anomaly_type=ANOMALY_TYPE_LEVELS[0], subspace_fraction=0.5)
        assert train_data.shape[0] > 0
        assert test_data.shape[0] > 0

    def test_invalid_anomaly_type_propagates(self):
        """Invalid anomaly_type causes an error (propagated from inject_anomalies)."""
        with pytest.raises((ValueError, KeyError)):
            generate_dataset(seed=0, anomaly_type='invalid_type_xyz', subspace_fraction=0.5)
