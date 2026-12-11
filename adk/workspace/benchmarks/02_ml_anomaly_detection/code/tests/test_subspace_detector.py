"""Unit tests for RandomSubspaceDetector from subspace_detector.py."""
import numpy as np
import pytest

from subspace_detector import RandomSubspaceDetector


@pytest.fixture
def synthetic_signal():
    """2D signal with injected spike anomaly.

    Shape (200, 4): 200 samples, 4 channels. A spike anomaly is injected
    at samples 95-104 across all channels.
    """
    rng = np.random.default_rng(42)
    n_samples = 200
    n_channels = 4
    t = np.linspace(0, 10 * np.pi, n_samples)

    signals = np.column_stack([
        np.sin(2.0 * t + 0.1) + rng.normal(0, 0.2, n_samples),
        np.cos(1.5 * t + 0.3) + rng.normal(0, 0.2, n_samples),
        np.sin(3.0 * t + 0.5) + rng.normal(0, 0.2, n_samples),
        np.cos(2.5 * t + 0.7) + rng.normal(0, 0.2, n_samples),
    ])

    # Inject spike anomaly at samples 95-104
    spike_start, spike_end = 95, 105
    signals[spike_start:spike_end, :] += 10.0

    return signals, spike_start, spike_end


class TestInit:
    """Tests for __init__ attribute storage."""

    def test_stores_attributes_correctly(self):
        det = RandomSubspaceDetector(n_estimators=15, subspace_dim=3, contamination=0.07, seed=99)
        assert det.n_estimators == 15
        assert det.subspace_dim == 3
        assert det.contamination == 0.07

    def test_stores_attributes_with_different_values(self):
        det = RandomSubspaceDetector(n_estimators=25, subspace_dim=2, contamination=0.1, seed=7)
        assert det.n_estimators == 25
        assert det.subspace_dim == 2
        assert det.contamination == 0.1


class TestFit:
    """Tests for fit method."""

    def test_fit_2d_array_succeeds(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        # Verify fitted state by confirming compute_scores works afterwards
        scores = det.compute_scores(signals)
        assert isinstance(scores, list)

    def test_fit_1d_array_raises_value_error(self):
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        one_d = np.random.default_rng(0).normal(0, 1, size=50)
        with pytest.raises(ValueError):
            det.fit(one_d)


class TestComputeScores:
    """Tests for compute_scores method."""

    def test_compute_scores_after_fit_returns_correct_shape(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        n_samples = signals.shape[0]
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        scores = det.compute_scores(signals)
        assert isinstance(scores, list)
        assert len(scores) == 1
        assert isinstance(scores[0], np.ndarray)
        assert scores[0].shape == (n_samples,)

    def test_compute_scores_returns_finite_floats(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        scores = det.compute_scores(signals)
        assert scores[0].dtype == np.float64
        assert np.all(np.isfinite(scores[0]))

    def test_compute_scores_before_fit_raises_runtime_error(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        with pytest.raises(RuntimeError):
            det.compute_scores(signals)


class TestPredict:
    """Tests for predict method."""

    def test_predict_after_fit_returns_binary_labels(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        n_samples = signals.shape[0]
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        labels = det.predict(signals, threshold=5.0)
        assert isinstance(labels, list)
        assert len(labels) == 1
        assert isinstance(labels[0], np.ndarray)
        assert labels[0].shape == (n_samples,)
        unique_vals = set(labels[0].tolist())
        assert unique_vals.issubset({0, 1})

    def test_predict_before_fit_raises_runtime_error(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        with pytest.raises(RuntimeError):
            det.predict(signals, threshold=5.0)


class TestDeterminism:
    """Tests for reproducibility with the same seed."""

    def test_same_seed_produces_identical_scores(self, synthetic_signal):
        signals, _, _ = synthetic_signal
        det1 = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det1.fit(signals)
        scores1 = det1.compute_scores(signals)

        det2 = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det2.fit(signals)
        scores2 = det2.compute_scores(signals)

        assert np.allclose(scores1[0], scores2[0])


class TestAnomalyDetection:
    """Tests that anomaly region scores higher than normal region."""

    def test_anomaly_region_scores_higher_than_normal(self, synthetic_signal):
        signals, spike_start, spike_end = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        scores = det.compute_scores(signals)
        score_array = scores[0]

        # Mean anomaly score in the spike region
        anomaly_mean_score = float(np.mean(score_array[spike_start:spike_end]))

        # Mean score in a normal region well away from the anomaly
        normal_region = np.concatenate([
            score_array[:spike_start - 10],
            score_array[spike_end + 10:]
        ])
        normal_mean_score = float(np.mean(normal_region))

        assert anomaly_mean_score > normal_mean_score

    def test_anomaly_region_score_exceeds_overall_mean(self, synthetic_signal):
        signals, spike_start, spike_end = synthetic_signal
        det = RandomSubspaceDetector(n_estimators=10, subspace_dim=2, contamination=0.05, seed=42)
        det.fit(signals)
        scores = det.compute_scores(signals)
        score_array = scores[0]

        overall_mean = float(np.mean(score_array))
        anomaly_mean = float(np.mean(score_array[spike_start:spike_end]))

        assert anomaly_mean > overall_mean
