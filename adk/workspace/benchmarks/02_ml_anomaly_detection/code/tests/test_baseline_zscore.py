import numpy as np
import pytest
from baseline_zscore import ZScoreDetector


class TestZScoreDetector:
    """Tests for the ZScoreDetector baseline class."""

    def test_fit_means_and_stds(self):
        """Test that fit correctly computes means and standard deviations."""
        detector = ZScoreDetector(threshold=3.0)
        X_train = np.array([[8, 15], [10, 20], [12, 25]], dtype=float)
        detector.fit(X_train)
        assert hasattr(detector, 'means_')
        assert hasattr(detector, 'stds_')
        expected_means = np.array([10.0, 20.0])
        assert np.allclose(detector.means_, expected_means)
        assert detector.stds_.shape == (2,)
        assert isinstance(detector.stds_, np.ndarray)

    def test_predict_scores_shape_and_type(self):
        """Test that predict_scores returns the correct shape and type."""
        detector = ZScoreDetector(threshold=3.0)
        X_train = np.array([[10, 20]], dtype=float)
        X_test = np.array([[10, 20], [12, 22]], dtype=float)
        detector.fit(X_train)
        scores = detector.predict_scores(X_test)
        assert scores.shape == (2, 2)
        assert isinstance(scores, np.ndarray)

    def test_predict_scores_normal_data(self):
        """Test that predict_scores returns small values for data near the mean."""
        detector = ZScoreDetector(threshold=3.0)
        X_train = np.array([[10, 20], [10, 20]], dtype=float)
        # Use a slightly wider range to have non-zero std
        X_train_wide = np.array([[8, 18], [12, 22]], dtype=float)
        detector.fit(X_train_wide)
        # Predict on the exact mean should yield 0.0 scores
        X_test = np.array([[10, 20]], dtype=float)
        scores = detector.predict_scores(X_test)
        assert np.allclose(scores, np.zeros((1, 2)))

    def test_predict_scores_detects_anomalies(self):
        """Test that predict_scores returns large values for anomalous data."""
        detector = ZScoreDetector(threshold=1.0)
        X_train = np.array([[0.0, 1.0], [0.1, 0.9], [-0.1, 1.1]], dtype=float)
        detector.fit(X_train)
        X_test = np.array([[100.0, 1.0]], dtype=float)
        scores = detector.predict_scores(X_test)
        # The first channel should have a very high Z-score
        assert scores[0, 0] > 1.0

    def test_fit_handles_zero_variance(self):
        """Test that fit sets std to 1.0 when variance is zero."""
        detector = ZScoreDetector(threshold=3.0)
        X_train = np.array([[10, 20], [12, 20], [8, 20]], dtype=float)
        detector.fit(X_train)
        assert detector.stds_[1] == 1.0
        assert detector.stds_[0] != 0.0

    def test_predict_scores_boundary_threshold(self):
        """Test behavior exactly at the threshold boundary in scores."""
        # We need to construct data that yields a Z-score of exactly 1.0
        # Z = |x - mean| / std => x = mean + std (if std > 0)
        detector = ZScoreDetector(threshold=1.0)
        X_train = np.array([[0, 0], [2, 2]], dtype=float)
        detector.fit(X_train)
        means = detector.means_ # [1, 1]
        stds = detector.stds_   # [1, 1]
        # x = 1 + 1*1 = 2 => Z=0
        # x = 1 + 1*1 = 2. Wait, let's make it precise.
        # mean=1, std=1. If x=2, |2-1|/1 = 1.0.
        X_test = np.array([[2, 2]], dtype=float)
        scores = detector.predict_scores(X_test)
        assert np.allclose(scores[0, :], 1.0)

    def test_predict_scores_all_channels_checked(self):
        """Test that scores are computed for all channels independently."""
        detector = ZScoreDetector(threshold=1.0)
        # Channel 0: [0, 2] -> mean=1, std=1.
        # Channel 1: [0, 0] -> mean=0, std=1 (due to zero variance handling).
        X_train = np.array([[0, 0], [2, 0]], dtype=float)
        detector.fit(X_train)
        
        # Test point: Channel 0 is at mean (Z=0), Channel 1 is far from mean.
        # For channel 1, std is 1.0. If we pick x=10, Z = |10-0|/1 = 10.
        X_test = np.array([[1, 10]], dtype=float)
        scores = detector.predict_scores(X_test)
        
        # Channel 0: mean=1, std=1. x=1 -> Z=0.
        assert np.isclose(scores[0, 0], 0.0)
        # Channel 1: mean=0, std=1. x=10 -> Z=10.
        assert np.isclose(scores[0, 1], 10.0)