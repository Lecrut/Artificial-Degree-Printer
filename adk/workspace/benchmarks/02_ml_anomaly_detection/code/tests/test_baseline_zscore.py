import numpy as np
import pytest
from academic_blueprint.parameters import Z_THRESHOLD, N_CHANNELS
from src.baseline_zscore import ZScoreDetector

def test_zscore_detector_init_default():
    """Test that ZScoreDetector initializes with default threshold."""
    detector = ZScoreDetector()
    assert detector.threshold == Z_THRESHOLD

def test_zscore_detector_init_custom():
    """Test that ZScoreDetector initializes with custom threshold."""
    custom_threshold = 2.5
    detector = ZScoreDetector(threshold=custom_threshold)
    assert detector.threshold == custom_threshold

def test_zscore_detector_predict_type():
    """Test that predict returns a list of integers."""
    detector = ZScoreDetector()
    # Create a simple dataset: 10 samples, 3 channels
    data = np.random.randn(10, 3)
    result = detector.predict(data)
    assert isinstance(result, list)
    assert all(isinstance(x, int) for x in result)

def test_zscore_detector_predict_length():
    """Test that predict returns list with length equal to number of samples."""
    detector = ZScoreDetector()
    data = np.random.randn(15, 4)
    result = detector.predict(data)
    assert len(result) == 15

def test_zscore_detector_predict_clean_data():
    """Test that clean data (small values) yields no anomalies."""
    detector = ZScoreDetector(threshold=3.0)
    # Create data where all values are very close to 0 (low variance)
    data = np.ones((20, 3)) * 0.001
    result = detector.predict(data)
    # If variance is very small, z-scores might be unstable, but if values are identical, z is undefined or 0.
    # Let's use normal-like small data instead to be safe.
    data = np.random.normal(0, 0.1, (20, 3))
    result = detector.predict(data)
    # With threshold 3.0, probability of |z|>3 is very low (0.3%)
    # Expect 0 anomalies for this small sample size, but strictly speaking it's probabilistic.
    # However, for "clean" data definition, we expect no anomalies.
    assert sum(result) == 0

def test_zscore_detector_detects_obvious_anomaly():
    """Test that an obvious anomaly is detected."""
    detector = ZScoreDetector(threshold=3.0)
    # 100 samples, 1 channel
    data = np.zeros((100, 1))
    # Inject a large anomaly at index 0
    data[0, 0] = 10.0
    result = detector.predict(data)
    # The first sample should be detected as anomaly (1)
    assert result[0] == 1

def test_zscore_detector_multi_channel_anomaly():
    """Test that an anomaly in any channel triggers detection."""
    detector = ZScoreDetector(threshold=3.0)
    # 100 samples, 3 channels
    data = np.zeros((100, 3))
    # Anomaly only in channel 2, sample 5
    data[5, 2] = 10.0
    result = detector.predict(data)
    assert result[5] == 1
    # Other samples in that channel should be 0
    assert result[0] == 0
    assert result[1] == 0
