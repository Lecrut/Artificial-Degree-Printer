import numpy as np
import pytest
from zscore_detector import ZscoreDetector
from research_parameters import Z_THRESHOLD

class TestZscoreDetector:

    def test_init_default_threshold(self):
        """Test that the default threshold is the global constant Z_THRESHOLD."""
        detector = ZscoreDetector()
        assert detector.threshold == Z_THRESHOLD

    def test_init_custom_threshold(self):
        """Test that the detector respects a custom threshold."""
        custom_threshold = 2.5
        detector = ZscoreDetector(threshold=custom_threshold)
        assert detector.threshold == custom_threshold

    def test_detect_returns_correct_type_and_length(self):
        """Test that detect returns a list of booleans with the same length as input."""
        detector = ZscoreDetector()
        data = [1.0, 2.0, 3.0, 4.0, 5.0]
        result = detector.detect(data)
        assert isinstance(result, list)
        assert len(result) == len(data)
        for flag in result:
            assert isinstance(flag, bool)

    def test_zero_std_is_non_anomalous(self):
        """Test that all elements are non-anomalous when standard deviation is zero."""
        detector = ZscoreDetector()
        data = [5.0, 5.0, 5.0, 5.0]
        result = detector.detect(data)
        assert all((flag is False for flag in result))

    def test_detect_outlier(self):
        """Test that a significant outlier is detected as an anomaly."""
        detector = ZscoreDetector()
        data = [10.0] * 99 + [1000.0]
        result = detector.detect(data)
        assert result[-1] is True

    def test_detect_normal_no_outliers(self):
        """Test that a dataset with no significant outliers detects no anomalies."""
        detector = ZscoreDetector()
        data = [1.0, 2.0, 1.0, 2.0, 1.5]
        result = detector.detect(data)
        assert all((flag is False for flag in result))

    def test_detect_multiple_outliers(self) -> None:
        """Test that multiple outliers are detected."""
        detector = ZscoreDetector()
        data = [1.0] * 98 + [1000.0, 2000.0]
        result = detector.detect(data)
        assert result[-1] is True
        assert result[-2] is True
        assert all((flag is False for flag in result[:-2]))
