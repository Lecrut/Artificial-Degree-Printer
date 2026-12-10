import numpy as np
import pytest
from data.synthetic_telemetry import generate_signal, inject_anomaly
from academic_blueprint.parameters import (
    N_CHANNELS,
    SIGNAL_LENGTH,
    ANOMALY_TYPES,
    SEEDS,
    MIN_ANOMALY_DURATION,
    MAX_ANOMALY_DURATION,
    SPIKE_MIN_MAG,
    SPIKE_MAX_MAG,
    SPIKE_ADJ_AMPLITUDE,
    DRIFT_MIN_SLOPE,
    DRIFT_MAX_SLOPE,
    DRIFT_ADJ_AMPLITUDE,
    NOISE_STD,
)


class TestGenerateSignal:
    """Tests for generate_signal function."""

    def test_returns_tuple_of_three(self):
        """generate_signal returns a tuple of (signal, ground_truth, injection_log)."""
        result = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=SEEDS[0])
        assert isinstance(result, tuple)
        assert len(result) == 3

    def test_signal_structure(self):
        """signal is a list of lists with correct shape [n_channels][length]."""
        signal, _, _ = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=SEEDS[0])
        assert isinstance(signal, list)
        assert len(signal) == N_CHANNELS
        for channel in signal:
            assert isinstance(channel, list)
            assert len(channel) == SIGNAL_LENGTH
            for val in channel:
                assert isinstance(val, (int, float))

    def test_ground_truth_is_list(self):
        """ground_truth is a list."""
        _, ground_truth, _ = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=SEEDS[0])
        assert isinstance(ground_truth, list)

    def test_injection_log_is_list(self):
        """injection_log is a list."""
        _, _, injection_log = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=SEEDS[0])
        assert isinstance(injection_log, list)

    def test_injection_log_not_empty(self):
        """With SIGNAL_LENGTH, anomalies should be injected (contamination > 0)."""
        _, _, injection_log = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=SEEDS[0])
        assert len(injection_log) > 0

    def test_deterministic_with_same_seed(self):
        """Same seed produces identical signals."""
        sig1, gt1, log1 = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=42)
        sig2, gt2, log2 = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=42)
        assert sig1 == sig2
        assert gt1 == gt2
        assert log1 == log2

    def test_different_seeds_differ(self):
        """Different seeds produce different signals."""
        sig1, _, _ = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=1)
        sig2, _, _ = generate_signal(N_CHANNELS, SIGNAL_LENGTH, rng=2)
        assert sig1 != sig2

    def test_invalid_n_channels_raises_valueerror(self):
        """n_channels <= 0 raises ValueError."""
        with pytest.raises(ValueError):
            generate_signal(0, SIGNAL_LENGTH, rng=SEEDS[0])
        with pytest.raises(ValueError):
            generate_signal(-1, SIGNAL_LENGTH, rng=SEEDS[0])

    def test_invalid_length_raises_valueerror(self):
        """length <= 0 raises ValueError."""
        with pytest.raises(ValueError):
            generate_signal(N_CHANNELS, 0, rng=SEEDS[0])
        with pytest.raises(ValueError):
            generate_signal(N_CHANNELS, -5, rng=SEEDS[0])

    def test_single_channel(self):
        """Works with n_channels=1."""
        signal, ground_truth, injection_log = generate_signal(1, SIGNAL_LENGTH, rng=SEEDS[0])
        assert len(signal) == 1
        assert len(signal[0]) == SIGNAL_LENGTH

    def test_small_length_may_have_empty_anomalies(self):
        """Very small length may produce empty ground_truth and injection_log."""
        signal, ground_truth, injection_log = generate_signal(N_CHANNELS, 5, rng=SEEDS[0])
        assert isinstance(ground_truth, list)
        assert isinstance(injection_log, list)
        assert len(signal) == N_CHANNELS


class TestInjectAnomaly:
    """Tests for inject_anomaly function."""

    def _make_clean_signal(self, n_channels=4, length=200):
        """Helper to create a clean signal for injection tests."""
        signal, _, _ = generate_signal(n_channels, length, rng=SEEDS[0])
        return signal

    def test_spike_injection_modifies_signal(self):
        """Spike injection changes signal values in the anomaly region."""
        signal = self._make_clean_signal()
        modified = inject_anomaly(signal, 'spike', 10, 5, 0, rng=SEEDS[0])
        # The anomaly region should differ from original
        region_changed = any(
            modified[0][i] != signal[0][i] for i in range(10, 15)
        )
        assert region_changed

    def test_spike_injection_does_not_modify_original(self):
        """inject_anomaly operates on a deep copy, original unchanged."""
        signal = self._make_clean_signal()
        original_copy = [ch[:] for ch in signal]
        inject_anomaly(signal, 'spike', 10, 5, 0, rng=SEEDS[0])
        assert signal == original_copy

    def test_spike_magnitude_within_bounds(self):
        """Spike magnitude respects SPIKE_MIN_MAG and SPIKE_MAX_MAG."""
        signal = self._make_clean_signal()
        modified = inject_anomaly(signal, 'spike', 10, 5, 0, rng=SEEDS[0])
        # Compute the difference in the anomaly region
        diffs = [
            abs(modified[0][i] - signal[0][i])
            for i in range(10, 15)
        ]
        max_diff = max(diffs)
        # The spike magnitude should be in [SPIKE_MIN_MAG, SPIKE_MAX_MAG]
        # Adjacent channels get reduced amplitude (SPIKE_ADJ_AMPLITUDE)
        assert max_diff >= SPIKE_MIN_MAG * SPIKE_ADJ_AMPLITUDE
        assert max_diff <= SPIKE_MAX_MAG * 1.1  # small tolerance

    def test_drift_injection_creates_monotonic_trend(self):
        """Drift injection introduces a linear ramp in the affected region."""
        signal = self._make_clean_signal(length=300)
        start = 50
        length = 30
        modified = inject_anomaly(signal, 'drift', start, length, 0, rng=SEEDS[0])
        # The difference should show a monotonic trend
        diffs = [modified[0][start + i] - signal[0][start + i] for i in range(length)]
        # Check if diffs are monotonically increasing or decreasing
        is_monotonic = all(diffs[i] <= diffs[i + 1] for i in range(len(diffs) - 1)) or \
                       all(diffs[i] >= diffs[i + 1] for i in range(len(diffs) - 1))
        assert is_monotonic

    def test_drift_slope_within_bounds(self):
        """Drift slope is within [DRIFT_MIN_SLOPE, DRIFT_MAX_SLOPE]."""
        signal = self._make_clean_signal(length=300)
        start = 50
        length = 30
        modified = inject_anomaly(signal, 'drift', start, length, 0, rng=SEEDS[0])
        diffs = [modified[0][start + i] - signal[0][start + i] for i in range(length)]
        # Estimate slope from first and last difference
        estimated_slope = (diffs[-1] - diffs[0]) / (length - 1)
        assert abs(estimated_slope) >= DRIFT_MIN_SLOPE * 0.5
        assert abs(estimated_slope) <= DRIFT_MAX_SLOPE * 2.0

    def test_dropout_zeroes_region(self):
        """Dropout injection sets the affected region to zero."""
        signal = self._make_clean_signal()
        start = 20
        length = 10
        modified = inject_anomaly(signal, 'dropout', start, length, 0, rng=SEEDS[0])
        # The affected region on primary channel should be zero
        for i in range(start, start + length):
            assert modified[0][i] == 0.0

    def test_unknown_anomaly_type_raises_valueerror(self):
        """Unknown anomaly_type raises ValueError."""
        signal = self._make_clean_signal()
        with pytest.raises(ValueError):
            inject_anomaly(signal, 'unknown_type', 10, 5, 0, rng=SEEDS[0])

    def test_negative_start_raises_valueerror(self):
        """start < 0 raises ValueError."""
        signal = self._make_clean_signal()
        with pytest.raises(ValueError):
            inject_anomaly(signal, 'spike', -1, 5, 0, rng=SEEDS[0])

    def test_truncation_when_exceeding_length(self):
        """If start + length exceeds channel length, anomaly is truncated."""
        signal = self._make_clean_signal(length=50)
        start = 45
        length = 20  # Would exceed length=50
        modified = inject_anomaly(signal, 'spike', start, length, 0, rng=SEEDS[0])
        # Should not raise, and result should have same dimensions
        assert len(modified) == len(signal)
        for ch in modified:
            assert len(ch) == len(signal[0])

    def test_returns_list_of_lists(self):
        """inject_anomaly returns a list of lists of floats."""
        signal = self._make_clean_signal()
        modified = inject_anomaly(signal, 'spike', 10, 5, 0, rng=SEEDS[0])
        assert isinstance(modified, list)
        for channel in modified:
            assert isinstance(channel, list)
            for val in channel:
                assert isinstance(val, (int, float))

    def test_deterministic_with_same_seed(self):
        """Same seed produces identical modified signal."""
        signal = self._make_clean_signal()
        mod1 = inject_anomaly(signal, 'spike', 10, 5, 0, rng=99)
        mod2 = inject_anomaly(signal, 'spike', 10, 5, 0, rng=99)
        assert mod1 == mod2

    def test_adjacent_channel_affected_for_spike(self):
        """Adjacent channels are affected with reduced amplitude for spike."""
        signal = self._make_clean_signal(n_channels=4)
        modified = inject_anomaly(signal, 'spike', 10, 5, 1, rng=SEEDS[0])
        # Channel 0 (adjacent before) should also change
        adjacent_changed = any(
            modified[0][i] != signal[0][i] for i in range(10, 15)
        )
        assert adjacent_changed

    def test_all_anomaly_types_work(self):
        """All declared anomaly types can be injected without error."""
        signal = self._make_clean_signal(length=300)
        for anomaly_type in ANOMALY_TYPES:
            modified = inject_anomaly(
                signal, anomaly_type, 50, 10, 0, rng=SEEDS[0]
            )
            assert isinstance(modified, list)
            assert len(modified) == len(signal)