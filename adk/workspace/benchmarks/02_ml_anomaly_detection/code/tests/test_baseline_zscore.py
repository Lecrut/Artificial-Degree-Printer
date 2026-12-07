import numpy as np
import pytest
from baseline_zscore import ZScoreDetector

def test_fit_updates_state():
    """
    Test that fit() computes mean and std, and that predict_proba uses them.
    We verify this by checking that the Z-score of the mean vector is 0.
    """
    np.random.seed(0)
    X = np.random.randn(100, 3)
    detector = ZScoreDetector()
    detector.fit(X)
    X_mean = np.mean(X, axis=0, keepdims=True)
    scores = detector.predict_proba(X_mean)
    assert np.isclose(scores[0], 0.0, atol=1e-10)

def test_shift_invariance():
    """
    Test that the detector is shift-invariant. Adding a constant vector to X should not change the scores.
    """
    np.random.seed(123)
    X = np.random.randn(50, 4)
    shift = np.array([10.0, -5.0, 2.0, 1.5])
    detector1 = ZScoreDetector()
    detector1.fit(X)
    scores1 = detector1.predict_proba(X)
    detector2 = ZScoreDetector()
    detector2.fit(X + shift)
    scores2 = detector2.predict_proba(X + shift)
    assert np.allclose(scores1, scores2, atol=1e-05)

def test_anomaly_score_greater_than_normal():
    """
    Test that a sample far from the distribution (anomaly) gets a higher score than a sample near the center.
    """
    np.random.seed(42)
    X_normal = np.random.randn(100, 2)
    detector = ZScoreDetector()
    detector.fit(X_normal)
    score_normal = detector.predict_proba(np.array([[0.0, 0.0]]))[0]
    X_anom = np.array([[10.0, 10.0]])
    score_anom = detector.predict_proba(X_anom)[0]
    assert score_anom > score_normal

def test_zero_std_handling():
    """
    Test that features with zero standard deviation are handled without raising errors (e.g., division by zero).
    """
    X = np.array([[1.0, 2.0], [1.0, 3.0], [1.0, 4.0]])
    detector = ZScoreDetector()
    detector.fit(X)
    scores = detector.predict_proba(X)
    for s in scores:
        assert np.isfinite(s)

def test_single_sample_std():
    """
    Test that a dataset with only one sample (std=0) is handled gracefully.
    """
    X = np.array([[1.0, 2.0]])
    detector = ZScoreDetector()
    detector.fit(X)
    scores = detector.predict_proba(X)
    assert np.isclose(scores[0], 0.0)
