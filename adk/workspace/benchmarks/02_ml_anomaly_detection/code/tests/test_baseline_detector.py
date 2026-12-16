import numpy as np
import pytest
from baseline_detector import ZScoreDetector

class TestZScoreDetectorInit:
    """Tests for ZScoreDetector initialization."""

    def test_init_stores_threshold(self):
        det = ZScoreDetector(threshold=2.5, rolling_window=10)
        assert det.threshold == 2.5

    def test_init_stores_rolling_window(self):
        det = ZScoreDetector(threshold=3.0, rolling_window=20)
        assert det.rolling_window == 20

    def test_init_has_default_parameters(self):
        det = ZScoreDetector()
        assert isinstance(det.threshold, float)
        assert isinstance(det.rolling_window, int)

class TestZScoreDetectorFit:
    """Tests for ZScoreDetector.fit."""

    def test_fit_returns_none(self):
        det = ZScoreDetector(threshold=3.0, rolling_window=5)
        signal = np.random.default_rng(42).standard_normal((2, 50))
        result = det.fit(signal)
        assert result is None

    def test_fit_allows_predict_afterward(self):
        rng = np.random.default_rng(0)
        signal = rng.standard_normal((3, 100))
        det = ZScoreDetector(threshold=3.0, rolling_window=10)
        det.fit(signal)
        labels = det.predict(signal)
        assert isinstance(labels, list)

class TestZScoreDetectorPredict:
    """Tests for ZScoreDetector.predict."""

    def test_predict_without_fit_raises_runtime_error(self):
        det = ZScoreDetector(threshold=3.0, rolling_window=5)
        signal = np.random.default_rng(0).standard_normal((2, 20))
        with pytest.raises(RuntimeError):
            det.predict(signal)

    def test_predict_returns_binary_list(self):
        rng = np.random.default_rng(1)
        signal = rng.standard_normal((2, 60))
        det = ZScoreDetector(threshold=3.0, rolling_window=10)
        det.fit(signal)
        labels = det.predict(signal)
        assert isinstance(labels, list)
        assert len(labels) == signal.shape[1]
        for val in labels:
            assert val in (0, 1)

    def test_predict_length_matches_n_samples(self):
        rng = np.random.default_rng(2)
        signal = rng.standard_normal((4, 80))
        det = ZScoreDetector(threshold=2.5, rolling_window=15)
        det.fit(signal)
        labels = det.predict(signal)
        assert len(labels) == 80

    def test_predict_no_anomalies_in_clean_signal(self):
        """A well-behaved clean random signal with a high threshold
        should produce very few or no anomalies."""
        rng = np.random.default_rng(3)
        signal = rng.standard_normal((3, 200))
        det = ZScoreDetector(threshold=5.0, rolling_window=50)
        det.fit(signal)
        labels = det.predict(signal)
        assert sum(labels) < 10

    def test_predict_detects_injected_anomaly_single_channel(self):
        """Positive test: a single-channel signal with an obvious spike
        should be flagged as anomalous."""
        rng = np.random.default_rng(4)
        n_samples = 200
        signal = rng.standard_normal((1, n_samples))
        signal[0, 100] = signal[0, :].mean() + 10 * signal[0, :].std()
        det = ZScoreDetector(threshold=2.0, rolling_window=50)
        det.fit(signal)
        labels = det.predict(signal)
        assert len(labels) == n_samples
        assert labels[100] == 1

    def test_predict_detects_spike_across_majority_channels(self):
        """Positive test: spike at position 100 in 2 of 3 channels;
        strict-majority (2 > 3/2) must flag it as anomaly."""
        rng = np.random.default_rng(42)
        n_channels = 3
        n_samples = 200
        signal = rng.standard_normal((n_channels, n_samples))
        for ch in (0, 1):
            local_mean = signal[ch, :100].mean()
            local_std = signal[ch, :100].std()
            signal[ch, 100] = local_mean + 5.0 * local_std
        det = ZScoreDetector(threshold=2.0, rolling_window=50)
        det.fit(signal)
        labels = det.predict(signal)
        assert labels[100] == 1

    def test_predict_majority_vote_multi_channel(self):
        """With 4 channels, a spike in 3 of them should trigger majority vote."""
        rng = np.random.default_rng(5)
        n_samples = 200
        signal = rng.standard_normal((4, n_samples))
        for ch in range(3):
            signal[ch, 150] = signal[ch, :].mean() + 10 * signal[ch, :].std()
        det = ZScoreDetector(threshold=2.0, rolling_window=50)
        det.fit(signal)
        labels = det.predict(signal)
        assert len(labels) == n_samples
        assert labels[150] == 1

    def test_predict_majority_vote_minority_not_flagged(self):
        """With 4 channels, a spike in only 1 channel should NOT trigger majority vote,
        provided the remaining channels are also clean."""
        rng = np.random.default_rng(6)
        n_samples = 200
        signal_clean = rng.standard_normal((3, n_samples))
        signal_clean[0, 120] = signal_clean[0, :].mean() + 10 * signal_clean[0, :].std()
        signal_clean4 = rng.standard_normal((4, n_samples))
        signal = np.vstack([signal_clean[:3], signal_clean4[3:]])
        det = ZScoreDetector(threshold=2.0, rolling_window=50)
        det.fit(signal)
        labels = det.predict(signal)
        assert len(labels) == n_samples
        assert labels[120] == 0

    def test_predict_signal_with_few_samples_than_window(self):
        """fit should work even when n_samples < rolling_window."""
        rng = np.random.default_rng(7)
        n_samples = 5
        signal = rng.standard_normal((2, n_samples))
        det = ZScoreDetector(threshold=3.0, rolling_window=20)
        det.fit(signal)
        labels = det.predict(signal)
        assert isinstance(labels, list)
        assert len(labels) == n_samples
        for val in labels:
            assert val in (0, 1)

    def test_refit_overwrites_statistics(self):
        """Calling fit again should overwrite stored statistics so that
        the detector behaves differently on signal1 after refitting
        on signal2's distribution."""
        rng = np.random.default_rng(8)
        n_samples = 50
        spike_position = 25
        signal1 = rng.standard_normal((2, n_samples))
        signal1[0, spike_position] = signal1[0, :].mean() + 10.0 * signal1[0, :].std()
        signal1[1, spike_position] = signal1[1, :].mean() + 10.0 * signal1[1, :].std()
        signal2 = rng.standard_normal((2, n_samples)) * 5 + 100
        det = ZScoreDetector(threshold=2.0, rolling_window=20)
        det.fit(signal1)
        det.fit(signal2)
        labels = det.predict(signal1)
        assert isinstance(labels, list)
        assert len(labels) == n_samples
        assert labels[spike_position] == 1
