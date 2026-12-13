import numpy as np
import pytest
from detector import detect_zscore, detect_rss, detect_adaptive_rss
import parameters


class TestDetectZscore:
    """Tests for the detect_zscore function."""

    def test_output_shape_and_types(self):
        """Output must be a tuple of (scores, binary_preds), both shape (N_SIGNAL_LENGTH,)."""
        signals = np.random.default_rng(parameters.RANDOM_SEEDS[0]).standard_normal(
            (parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH)
        )
        scores, binary_preds = detect_zscore(signals, parameters.Z_SCORE_THRESHOLD_STATIC)
        assert isinstance(scores, np.ndarray)
        assert scores.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(scores.dtype, np.floating)
        assert np.all(scores >= 0.0)
        assert isinstance(binary_preds, np.ndarray)
        assert binary_preds.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(binary_preds.dtype, np.floating)
        assert np.all((binary_preds == 0.0) | (binary_preds == 1.0))

    def test_detects_clear_spike(self):
        """A large single-channel spike must be detected as anomaly."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        signals = np.zeros((ch, n))
        anomaly_idx = n // 2
        signals[0, anomaly_idx] = 50.0
        scores, binary_preds = detect_zscore(signals, parameters.Z_SCORE_THRESHOLD_STATIC)
        assert binary_preds[anomaly_idx] == 1.0
        assert scores[anomaly_idx] > 0.0

    def test_clean_signal_has_low_anomaly_rate_high_threshold(self):
        """Standard normal noise with a very high threshold should yield very few anomalies."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        _, binary_preds = detect_zscore(signals, 5.0)
        assert binary_preds.sum() < 0.05 * parameters.N_SIGNAL_LENGTH

    def test_all_constant_channels_zero_variance(self):
        """When all channels are constant (std==0), z-scores are treated as 0 -> no anomaly."""
        signals = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH)) * 3.0
        scores, binary_preds = detect_zscore(signals, parameters.Z_SCORE_THRESHOLD_STATIC)
        assert not binary_preds.any()
        assert np.allclose(scores, 0.0)

    def test_threshold_is_respected(self):
        """Lower threshold should flag more samples than higher threshold on same data."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        _, low_binary = detect_zscore(signals, 1.5)
        _, high_binary = detect_zscore(signals, 3.0)
        assert high_binary.sum() <= low_binary.sum()

    def test_logical_or_across_channels(self):
        """Anomaly on any single channel should flag the sample."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        signals = np.zeros((ch, n))
        signals[2, 10] = 100.0
        _, binary_preds = detect_zscore(signals, parameters.Z_SCORE_THRESHOLD_STATIC)
        assert binary_preds[10] == 1.0

    def test_max_absolute_zscore_across_channels(self):
        """Score equals the max absolute z-score across all channels at each index."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((ch, n))
        scores, _ = detect_zscore(signals, parameters.Z_SCORE_THRESHOLD_STATIC)
        for t in range(n):
            channel_vals = []
            for c in range(ch):
                std = np.std(signals[c])
                if std == 0:
                    channel_vals.append(0.0)
                else:
                    channel_vals.append(abs((signals[c, t] - np.mean(signals[c])) / std))
            expected_max = max(channel_vals)
            assert np.isclose(scores[t], expected_max, rtol=1e-10)


class TestDetectRss:
    """Tests for the detect_rss function."""

    def test_output_shape_and_types(self):
        """Output must be a tuple of (scores, binary_preds), both shape (N_SIGNAL_LENGTH,)."""
        signals = np.random.default_rng(parameters.RANDOM_SEEDS[0]).standard_normal(
            (parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH)
        )
        scores, binary_preds = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_MID, parameters.Z_SCORE_THRESHOLD_STATIC,
            parameters.RANDOM_SEEDS[0]
        )
        assert isinstance(scores, np.ndarray)
        assert scores.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(scores.dtype, np.floating)
        assert np.all(scores >= 0.0) and np.all(scores <= 1.0)
        assert isinstance(binary_preds, np.ndarray)
        assert binary_preds.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(binary_preds.dtype, np.floating)
        assert np.all((binary_preds == 0.0) | (binary_preds == 1.0))

    def test_determinism_same_seed(self):
        """Two calls with the same seed must produce identical results."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        r1 = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_MID, parameters.Z_SCORE_THRESHOLD_STATIC,
            parameters.RANDOM_SEEDS[0]
        )
        r2 = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_MID, parameters.Z_SCORE_THRESHOLD_STATIC,
            parameters.RANDOM_SEEDS[0]
        )
        assert np.array_equal(r1[0], r2[0])
        assert np.array_equal(r1[1], r2[1])

    def test_detects_spike_anomaly(self):
        """RSS detector should detect a strong single-channel spike."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        signals = np.zeros((ch, n))
        anomaly_idx = n // 3
        signals[1, anomaly_idx] = 40.0
        _, binary_preds = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_HIGH, parameters.Z_SCORE_THRESHOLD_STATIC,
            parameters.RANDOM_SEEDS[0]
        )
        assert binary_preds[anomaly_idx] == 1.0

    def test_high_threshold_few_anomalies_on_clean_data(self):
        """Very high threshold should produce very few or no anomalies on normal data."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        _, binary_preds = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_MID, 5.0,
            parameters.RANDOM_SEEDS[0]
        )
        assert binary_preds.sum() < 0.05 * parameters.N_SIGNAL_LENGTH

    def test_majority_vote_logic(self):
        """Binary prediction should be 1.0 iff score > 0.5 (majority vote)."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        scores, binary_preds = detect_rss(
            signals, parameters.N_SUBSPACES_STATIC,
            parameters.SUBSPACE_FRACTION_MID, parameters.Z_SCORE_THRESHOLD_STATIC,
            parameters.RANDOM_SEEDS[0]
        )
        expected_binary = (scores > 0.5).astype(np.float64)
        assert np.array_equal(binary_preds, expected_binary)


class TestDetectAdaptiveRss:
    """Tests for the detect_adaptive_rss function."""

    def test_output_shape_and_types(self):
        """Output must be a tuple of (scores, binary_preds), both shape (N_SIGNAL_LENGTH,)."""
        signals = np.random.default_rng(parameters.RANDOM_SEEDS[0]).standard_normal(
            (parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH)
        )
        scores, binary_preds = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        assert isinstance(scores, np.ndarray)
        assert scores.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(scores.dtype, np.floating)
        assert np.all(scores >= 0.0) and np.all(scores <= 1.0)
        assert isinstance(binary_preds, np.ndarray)
        assert binary_preds.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.issubdtype(binary_preds.dtype, np.floating)
        assert np.all((binary_preds == 0.0) | (binary_preds == 1.0))

    def test_determinism_same_seed(self):
        """Two calls with the same seed must produce identical results."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        r1 = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        r2 = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        assert np.array_equal(r1[0], r2[0])
        assert np.array_equal(r1[1], r2[1])

    def test_detects_spike_anomaly(self):
        """Adaptive RSS should detect a strong spike across all channels."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((ch, n)) * 0.01
        anomaly_idx = n // 4
        signals[:, anomaly_idx] = 40.0
        _, binary_preds = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        assert binary_preds[anomaly_idx] == 1.0

    def test_correlated_channels_handled_without_error(self):
        """Detector should handle correlated channels without error and return correct shapes."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        base = rng.standard_normal(n)
        signals = np.zeros((ch, n))
        for i in range(ch):
            signals[i] = base + rng.standard_normal(n) * 0.1
        scores, binary_preds = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        assert isinstance(scores, np.ndarray)
        assert scores.shape == (parameters.N_SIGNAL_LENGTH,)
        assert isinstance(binary_preds, np.ndarray)
        assert binary_preds.shape == (parameters.N_SIGNAL_LENGTH,)
        assert np.all(scores >= 0.0) and np.all(scores <= 1.0)
        assert np.all((binary_preds == 0.0) | (binary_preds == 1.0))

    def test_high_threshold_few_anomalies_on_clean_data(self):
        """Very high threshold should produce very few or no anomalies on normal data."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        _, binary_preds = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            5.0, parameters.RANDOM_SEEDS[0]
        )
        assert binary_preds.sum() < 0.05 * parameters.N_SIGNAL_LENGTH

    def test_majority_vote_logic(self):
        """Binary prediction should be 1.0 iff score > 0.5 (majority vote)."""
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
        scores, binary_preds = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        expected_binary = (scores > 0.5).astype(np.float64)
        assert np.array_equal(binary_preds, expected_binary)

    def test_different_seed_different_subspace_selection(self):
        """Different seeds should produce different subspace selections on borderline data."""
        n = parameters.N_SIGNAL_LENGTH
        ch = parameters.N_CHANNELS
        rng = np.random.default_rng(parameters.RANDOM_SEEDS[0])
        signals = rng.standard_normal((ch, n)) * 0.5
        signals[0, 10] = 5.0
        signals[1, 20] = 4.0
        r1 = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[0]
        )
        r2 = detect_adaptive_rss(
            signals, parameters.N_SUBSPACES_ADAPTIVE,
            parameters.Z_SCORE_THRESHOLD_ADAPTIVE, parameters.RANDOM_SEEDS[1]
        )
        assert not np.array_equal(r1[0], r2[0]) or not np.array_equal(r1[1], r2[1])
