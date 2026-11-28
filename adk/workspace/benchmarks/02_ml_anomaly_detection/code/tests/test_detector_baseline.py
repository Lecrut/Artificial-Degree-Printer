import numpy as np
import pytest
from detector_baseline import detect_zscore
from params import Z_THRESHOLD, SEQUENCE_LENGTH, CHANNEL_COUNT


class TestDetectZscore:
    """Tests for the static univariate Z-score anomaly detector."""

    def test_interface_signature(self):
        """Verify function signature and import path."""
        assert callable(detect_zscore)
        # Check that it accepts a numpy array
        import inspect
        sig = inspect.signature(detect_zscore)
        params = list(sig.parameters.keys())
        assert params == ['signal']

    def test_output_shape(self):
        """Test that output shape is (SEQUENCE_LENGTH,) as per interface."""
        signal = np.zeros((CHANNEL_COUNT, SEQUENCE_LENGTH))
        # Add tiny noise to avoid std=0 issues which are edge cases,
        # but ensure the main structural test passes with valid data.
        rng = np.random.default_rng(42)
        signal += rng.normal(0, 1e-6, (CHANNEL_COUNT, SEQUENCE_LENGTH))
        result = detect_zscore(signal)
        assert isinstance(result, np.ndarray), "Output should be a numpy array"
        assert result.shape == (SEQUENCE_LENGTH,), f"Expected shape {(SEQUENCE_LENGTH,)}, got {result.shape}"

    def test_output_type(self):
        """Test that output type is boolean."""
        rng = np.random.default_rng(42)
        signal = rng.normal(0, 1, (CHANNEL_COUNT, SEQUENCE_LENGTH))
        result = detect_zscore(signal)
        assert result.dtype == np.bool_, "Output dtype should be bool"

    def test_detects_anomalies_with_large_deviation(self):
        """Test that samples exceeding Z_THRESHOLD are detected."""
        # Create a signal where the last sample has a large deviation in all channels.
        rng = np.random.default_rng(42)
        signal = rng.normal(0, 0.1, (CHANNEL_COUNT, SEQUENCE_LENGTH))

        # Set the last sample to be far away from the mean (~0) and std (~0.1)
        deviation = Z_THRESHOLD * 5.0
        signal[:, -1] += deviation

        result = detect_zscore(signal)

        assert bool(result[-1]) == True, "The anomalous last sample should be flagged as True"

    def test_deterministic_with_seed(self):
        """Test that identical inputs produce identical outputs."""
        rng = np.random.default_rng(42)
        signal = rng.normal(0, 1, (CHANNEL_COUNT, SEQUENCE_LENGTH))
        result1 = detect_zscore(signal.copy())
        result2 = detect_zscore(signal.copy())
        assert np.array_equal(result1, result2), "Output should be deterministic for same input"

    def test_one_channel_enough_to_flag(self):
        """Test that if at least one channel is anomalous, the time step is flagged."""
        rng = np.random.default_rng(42)
        signal = rng.normal(0, 0.1, (CHANNEL_COUNT, SEQUENCE_LENGTH))
        # Inject anomaly in only the first channel of the last sample
        deviation = Z_THRESHOLD * 5.0
        signal[0, -1] += deviation

        result = detect_zscore(signal)
        assert bool(result[-1]) == True, "Time step should be flagged because at least one channel is anomalous"
