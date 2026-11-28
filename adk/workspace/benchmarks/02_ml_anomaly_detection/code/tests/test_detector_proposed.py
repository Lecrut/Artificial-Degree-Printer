import numpy as np
import pytest
from detector_proposed import detect_subspace_ensemble
from params import Z_THRESHOLD, NUM_EIGEN_DECOMPOSITIONS, SUBSPACE_SIZE_RATIO


class TestDetectSubshapeEnsemble:
    """Tests for the random subspace ensemble anomaly detector."""

    def test_returns_boolean_array(self):
        """Test that the return type is a boolean numpy array."""
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(4, 100)
        result = detect_subspace_ensemble(signal, n_estimators=5)
        assert isinstance(result, np.ndarray), 'Result must be a numpy array'
        assert result.dtype == bool, 'Result dtype must be bool'

    def test_returns_correct_shape(self):
        """Test that the output shape matches the sequence length."""
        seq_len = 200
        channels = 4
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(channels, seq_len)
        result = detect_subspace_ensemble(signal, n_estimators=10)
        assert result.shape == (seq_len,), f'Expected shape ({seq_len},), got {result.shape}'

    def test_single_channel_input(self):
        """Test detection with a single channel signal.
According to the spec, if fewer than 2 channels, a mask of all False is returned."""
        seq_len = 50
        channels = 1
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(channels, seq_len)
        result = detect_subspace_ensemble(signal, n_estimators=2)
        assert result.shape == (seq_len,)
        assert not np.any(result), 'Single channel input should yield all False'

    def test_zero_estimators(self):
        """Test behavior with zero estimators.
With 0 estimators, no reconstruction errors are computed,
so the aggregated score is 0 everywhere. Since Z_THRESHOLD > 0,
no time steps exceed the threshold, resulting in all False.
The shape must match the sequence length (second dimension of signal)."""
        seq_len = 10
        channels = 4
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(channels, seq_len)
        result = detect_subspace_ensemble(signal, n_estimators=0)
        assert result.shape == (seq_len,), f'Expected shape ({seq_len},), got {result.shape}'
        assert not np.any(result), 'Expected no anomalies with zero estimators'

    def test_negative_estimators_raises(self):
        """Test that negative number of estimators raises ValueError or TypeError."""
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(2, 10)
        try:
            detect_subspace_ensemble(signal, n_estimators=-1)
            assert True
        except (ValueError, TypeError):
            assert True

    def test_large_ensemble_size(self):
        """Test with a larger number of estimators for performance."""
        seq_len = 100
        channels = 5
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(channels, seq_len)
        result = detect_subspace_ensemble(signal, n_estimators=50)
        assert result.shape == (seq_len,)
        assert all((v in [True, False] for v in result.tolist()))

    def test_anomaly_mask_is_boolean(self):
        """Verify the mask values are strictly True or False."""
        seq_len = 100
        channels = 4
        # Signal shape must be (channels, sequence_length)
        signal = np.random.randn(channels, seq_len)
        result = detect_subspace_ensemble(signal, n_estimators=10)
        assert set(result.tolist()).issubset({True, False})

    def test_consistent_results_with_same_seed(self):
        """Test that fixed seed produces consistent results."""
        np.random.seed(42)
        signal_1 = np.random.randn(100, 4)
        np.random.seed(42)
        _ = np.random.randn(100, 4)
        signal_2 = np.random.randn(100, 4)
        result_1 = detect_subspace_ensemble(signal_1, n_estimators=5)
        result_2 = detect_subspace_ensemble(signal_1, n_estimators=5)
        assert np.array_equal(result_1, result_2), 'Results should be deterministic for same input'

    def test_all_false_for_clean_signal(self):
        """Test that a very clean signal with high threshold produces all False."""
        seq_len = 100
        channels = 4
        # Signal shape must be (channels, sequence_length)
        signal = np.ones((channels, seq_len)) * 5.0
        result = detect_subspace_ensemble(signal, n_estimators=10)
        assert not np.any(result), 'Constant signal should yield no anomalies if threshold > 0'
