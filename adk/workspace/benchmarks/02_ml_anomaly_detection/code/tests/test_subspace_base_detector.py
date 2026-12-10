import pytest
import numpy as np
from detectors.subspace_base_detector import SubspaceBaseDetector
from academic_blueprint.parameters import (
    N_CHANNELS,
    SUBSPACE_FRACTION,
    ROLLING_WINDOW,
    MAD_SCALE_FACTOR,
    ZSCORE_THRESHOLD,
)


@pytest.fixture
def detector():
    return SubspaceBaseDetector()


def _make_signal(n_samples=200, n_channels=N_CHANNELS, seed=42):
    rng = np.random.default_rng(seed)
    return rng.standard_normal((n_samples, n_channels)).tolist()


def _make_normal_signal(n_samples=200, n_channels=N_CHANNELS, seed=42):
    rng = np.random.default_rng(seed)
    return rng.standard_normal((n_samples, n_channels)).tolist()


def _make_signal_with_spike(n_samples=200, n_channels=N_CHANNELS,
                            spike_time=100, magnitude=15.0, seed=42):
    rng = np.random.default_rng(seed)
    signal = rng.standard_normal((n_samples, n_channels))
    signal[spike_time, 0] += magnitude
    return signal.tolist()


def _subspace_channels(detector):
    n_ch = int(N_CHANNELS * SUBSPACE_FRACTION)
    return list(range(n_ch))


class TestFit:
    def test_fit_returns_none(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        result = detector.fit(signal, channels)
        assert result is None

    def test_fit_does_not_modify_signal(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        original = [row[:] for row in signal]
        detector.fit(signal, channels)
        assert signal == original


class TestPredict:
    def test_predict_returns_empty_for_empty_signal(self, detector):
        channels = _subspace_channels(detector)
        detector.fit([], channels)
        result = detector.predict([], channels)
        assert result == []

    def test_predict_correct_length(self, detector):
        n = 150
        signal = _make_signal(n_samples=n)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        assert len(result) == n

    def test_predict_returns_binary_values(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        assert all(label in (0, 1) for label in result)

    def test_predict_returns_list(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        assert isinstance(result, list)

    def test_predict_detects_spike(self, detector):
        n = 200
        spike_time = 100
        signal = _make_signal_with_spike(n_samples=n, spike_time=spike_time,
                                         magnitude=15.0)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        assert result[spike_time] == 1

    def test_predict_flags_few_anomalies_on_clean_signal(self, detector):
        n = 300
        signal = _make_signal(n_samples=n, seed=99)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        n_anomalies = sum(result)
        assert n_anomalies <= 0.10 * n

    def test_predict_labels_are_int_not_numpy(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.predict(signal, channels)
        assert all(type(label) is int for label in result)


class TestScore:
    def test_score_returns_empty_for_empty_signal(self, detector):
        channels = _subspace_channels(detector)
        detector.fit([], channels)
        result = detector.score([], channels)
        assert result == []

    def test_score_returns_list(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)
        assert isinstance(result, list)

    def test_score_correct_length(self, detector):
        n = 150
        signal = _make_signal(n_samples=n)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)
        assert len(result) == n

    def test_score_values_are_non_negative(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)
        assert all(s >= 0.0 for s in result)

    def test_score_returns_floats(self, detector):
        signal = _make_signal()
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)
        assert all(isinstance(s, float) for s in result)

    def test_score_higher_at_spike(self, detector):
        n = 200
        spike_time = 100
        signal = _make_signal_with_spike(n_samples=n, spike_time=spike_time,
                                         magnitude=15.0)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)
        assert result[spike_time] > result[spike_time - 1]
        assert result[spike_time] > result[spike_time + 1]

    def test_score_is_max_across_channels(self, detector):
        n = 200
        spike_time = 100
        signal = _make_signal_with_spike(n_samples=n, spike_time=spike_time,
                                         magnitude=15.0)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        result = detector.score(signal, channels)

        single_ch_scores = []
        for ch in channels:
            detector.fit(signal, [ch])
            single_ch_scores.append(detector.score(signal, [ch]))

        for t in range(n):
            expected_max = max(scores[t] for scores in single_ch_scores)
            assert abs(result[t] - expected_max) < 1e-10

    def test_refit_replaces_statistics(self, detector):
        n = 200
        signal1 = _make_signal(n_samples=n, seed=1)
        signal2 = _make_signal(n_samples=n, seed=2)
        channels = _subspace_channels(detector)

        detector.fit(signal1, channels)
        scores_first = detector.score(signal1, channels)

        detector.fit(signal2, channels)
        scores_after_refit = detector.score(signal1, channels)

        detector.fit(signal1, channels)
        scores_restored = detector.score(signal1, channels)

        assert all(abs(a - c) < 1e-10 for a, c in zip(scores_first, scores_restored))
        assert not all(abs(a - b) < 1e-10 for a, b in zip(scores_first, scores_after_refit))

    def test_score_at_spike_exceeds_threshold(self, detector):
        """A large injected spike must produce a score that exceeds ZSCORE_THRESHOLD,
        proving the detector computes non-trivial residuals and flags the anomaly."""
        n = 200
        spike_time = 100
        signal = _make_signal_with_spike(n_samples=n, spike_time=spike_time,
                                         magnitude=20.0)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        scores = detector.score(signal, channels)
        assert scores[spike_time] > ZSCORE_THRESHOLD

    def test_predict_labels_spike_as_anomalous(self, detector):
        """The detector must flag a large injected spike as anomalous (label 1),
        distinguishing it from a degenerate all-zero implementation."""
        n = 200
        spike_time = 100
        signal = _make_signal_with_spike(n_samples=n, spike_time=spike_time,
                                         magnitude=20.0)
        channels = _subspace_channels(detector)
        detector.fit(signal, channels)
        labels = detector.predict(signal, channels)
        assert labels[spike_time] == 1
        assert sum(labels) > 0
