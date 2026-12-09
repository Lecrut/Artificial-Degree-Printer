import pytest
import numpy as np
from models.zscore_detector import ZScoreDetector
from academic_blueprint.parameters import ENVELOPE_WINDOW, Z_THRESHOLD

class TestZScoreDetector:
    def test_init_defaults(self):
        """Test that the detector initializes with default parameters from constants."""
        detector = ZScoreDetector()
        assert detector.window == ENVELOPE_WINDOW
        assert detector.threshold == Z_THRESHOLD

    def test_init_custom_params(self):
        """Test that the detector respects custom parameters."""
        window = 10
        threshold = 2.5
        detector = ZScoreDetector(window=window, threshold=threshold)
        assert detector.window == window
        assert detector.threshold == threshold

    def test_init_deterministic(self):
        """Test that two detectors with same params are identical (behaviorally)."""
        d1 = ZScoreDetector(window=5, threshold=1.5)
        d2 = ZScoreDetector(window=5, threshold=1.5)
        
        # Test behavioral equivalence with a simple signal
        signal = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]
        res1 = d1.predict(signal)
        res2 = d2.predict(signal)
        assert res1 == res2

    def test_empty_signal(self):
        """Test that an empty signal returns an empty list."""
        detector = ZScoreDetector()
        result = detector.predict([])
        assert result == []

    def test_short_signal(self):
        """Test signal shorter than the window returns all False."""
        window = 10
        detector = ZScoreDetector(window=window, threshold=2.0)
        # Signal of length 5, which is less than window 10
        signal = [0.0, 1.0, -1.0, 2.0, -2.0]
        result = detector.predict(signal)
        
        assert len(result) == len(signal)
        assert all(annot == False for annot in result)

    def test_normal_signal(self):
        """Test that a normal, noise-free signal does not trigger anomalies."""
        # Use a window large enough to cover the signal to avoid history issues
        # or just check that variance is low relative to mean
        detector = ZScoreDetector(window=5, threshold=2.0)
        # A very stable signal
        signal = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
        result = detector.predict(signal)
        # Should be all False (or at least no anomalies where std=0 is handled as 0)
        # Since std=0, z=0, 0 < 2.0, so False
        assert result == [False] * len(signal)

    def test_detect_anomaly(self):
        """Test that a large spike is detected as an anomaly."""
        window = 5
        threshold = 1.5
        detector = ZScoreDetector(window=window, threshold=threshold)
        
        # Generate a signal with a spike at index 7
        # 0-4: history for first window (all 0)
        # 5-6: normal (0)
        # 7: spike (100)
        # 8-9: normal (0)
        signal = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 100.0, 0.0, 0.0]
        
        result = detector.predict(signal)
        
        # At index 7, the window covers indices 2,3,4,5,6 (all 0.0).
        # Mean = 0, Std = 0.
        # According to docstring: "If the standard deviation is zero, Z-score is treated as 0.0."
        # So at index 7, Z-score is 0.0. 0.0 is not > 1.5. So result[7] should be False.
        
        # Let's create a case where std is non-zero.
        # Signal: 0, 1, -1, 0, 1, -1, 0, 100, 0
        # Window = 5.
        # At index 7: Window is 2..6 -> [-1, 0, 1, -1, 0]. Mean = -0.2. Std > 0.
        # Z = (100 - (-0.2)) / std. This will be huge. > 1.5. So True.
        
        signal = [0.0, 1.0, -1.0, 0.0, 1.0, -1.0, 0.0, 100.0, 0.0]
        result = detector.predict(signal)
        
        # Indices 0-4: False (insufficient history)
        assert result[0] == False
        assert result[1] == False
        assert result[2] == False
        assert result[3] == False
        assert result[4] == False

        # Index 5: Window 0..4 [0, 1, -1, 0, 1]. Mean = 0.2. Std ~ 0.748. Z = ( -1 - 0.2 ) / 0.748 < -1.5. True.
        # Wait, the signal value at 5 is -1.0.
        # Let's just check that SOME index is True where we expect an anomaly.
        # The spike at 7 should definitely be detected if the window before it is normal-ish.
        assert result[7] == True

    def test_zero_std_handling(self):
        """Test that zero standard deviation results in no anomaly (Z=0)."""
        window = 3
        threshold = 1.0
        detector = ZScoreDetector(window=window, threshold=threshold)
        
        # Signal with constant values
        signal = [5.0, 5.0, 5.0, 5.0, 5.0, 10.0, 5.0]
        
        # Index 5: Window 2..4 [5, 5, 5]. Mean = 5, Std = 0.
        # Docstring says: Z-score treated as 0.0.
        # 0.0 is not > 1.0. So result[5] should be False.
        # Even though 10.0 is very different from 5.0, the static Z-score with 0 std fails.
        result = detector.predict(signal)
        assert result[5] == False
        
        # Check other indices
        # Index 2: Window 0..1 (only 2 samples? No, window=3 requires 3 previous samples).
        # "For the first `window` time steps (insufficient history), the value is treated as normal (False)."
        # So indices 0, 1, 2 are False.
        assert result[0] == False
        assert result[1] == False
        assert result[2] == False
        
        # Index 3: Window 0..2 [5, 5, 5]. Mean 5, Std 0. Z=0. False.
        assert result[3] == False
        
        # Index 4: Window 1..3 [5, 5, 5]. Mean 5, Std 0. Z=0. False.
        assert result[4] == False
        
        # Index 6: Window 3..5 [5, 5, 10]. Mean = 20/3 = 6.66. Std > 0.
        # Val = 5. Z = (5 - 6.66) / std.
        # Std of [5, 5, 10]: Variance = ((5-6.66)^2 + (5-6.66)^2 + (10-6.66)^2)/3 = (2.77 + 2.77 + 11.11)/3 = 5.55. Std = 2.35.
        # Z = -1.66 / 2.35 = -0.7. |Z| < 1.0. False.
        assert result[6] == False

    def test_return_type(self):
        """Test that predict returns a list of booleans."""
        detector = ZScoreDetector(window=2, threshold=2.0)
        signal = [0.0, 1.0, 2.0, 3.0]
        result = detector.predict(signal)
        
        assert isinstance(result, list)
        assert all(isinstance(x, bool) for x in result)

    def test_length_preservation(self):
        """Test that output length matches input length."""
        detector = ZScoreDetector(window=5, threshold=2.0)
        signal = list(np.random.rand(20))
        result = detector.predict(signal)
        assert len(result) == 20

    def test_negative_anomaly(self):
        """Test that a negative spike is detected."""
        window = 5
        threshold = 1.5
        detector = ZScoreDetector(window=window, threshold=threshold)
        
        # Signal with a negative spike
        signal = [0.0, 1.0, -1.0, 0.0, 1.0, -1.0, 0.0, -100.0, 0.0]
        result = detector.predict(signal)
        
        # Index 7 should be True (Z < -1.5)
        assert result[7] == True
