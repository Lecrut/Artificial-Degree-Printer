import numpy as np
import pytest
from parameters import N_CHANNELS, N_ENSEMBLE_MEMBERS, FEATURE_FRACTION
from proposed_detector import RandomSubspaceEnsemble


def test_init_attributes() -> None:
    """Test that the instance attributes match the initialization parameters."""
    detector = RandomSubspaceEnsemble(n_members=5, feature_fraction=0.5)
    assert detector.n_members == 5
    assert detector.feature_fraction == 0.5


def test_init_defaults() -> None:
    """Test that default parameters are used when not provided."""
    detector = RandomSubspaceEnsemble()
    assert detector.n_members == N_ENSEMBLE_MEMBERS
    assert detector.feature_fraction == FEATURE_FRACTION


def test_detect_returns_correct_shape() -> None:
    """Test that detect returns a list of booleans with the correct length."""
    n_samples = 20
    n_channels = 3
    # Random normal data
    data = np.random.randn(n_samples, n_channels)
    detector = RandomSubspaceEnsemble(n_members=3, feature_fraction=1.0)
    detector.fit(data)
    result = detector.detect(data)
    
    assert isinstance(result, list)
    assert len(result) == n_samples
    assert all(isinstance(b, bool) or isinstance(b, np.bool_) for b in result)


def test_detect_detects_injected_anomaly() -> None:
    """Test that a clearly injected anomaly is detected.
    
    This is a positive test: if the detector did nothing (returned all False), 
    this test would fail.
    """
    n_samples = 100
    n_channels = 3
    
    # Create normal data
    np.random.seed(42)
    data = np.random.randn(n_samples, n_channels)
    
    # Inject a large anomaly at index 50
    anomaly_index = 50
    data[anomaly_index] = [10.0, 10.0, 10.0]
    
    detector = RandomSubspaceEnsemble(n_members=5, feature_fraction=1.0)
    detector.fit(data)
    result = detector.detect(data)
    
    # The anomaly should be detected
    assert result[anomaly_index] == True, "The injected anomaly at index 50 was not detected."


def test_detect_clean_data() -> None:
    """Test that clean data without anomalies results in few or no detections."""
    n_samples = 100
    n_channels = 3
    
    # Create clean normal data
    np.random.seed(42)
    data = np.random.randn(n_samples, n_channels)
    
    detector = RandomSubspaceEnsemble(n_members=5, feature_fraction=1.0)
    detector.fit(data)
    result = detector.detect(data)
    
    # With pure normal data, the number of false positives should be low
    # We don't assert 0 strictly, but a reasonable upper bound based on the nature of the algorithm
    # If it detects more than 10% of clean points, it's likely not robust or thresholded well
    n_detected = sum(1 for b in result if b)
    assert n_detected < 0.1 * n_samples
