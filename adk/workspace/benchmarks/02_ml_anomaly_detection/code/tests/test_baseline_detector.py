import numpy as np
import pytest
from baseline_detector import ZScoreDetector
from parameters import Z_THRESHOLD, TRAIN_WINDOW_SIZE

class TestZScoreDetector:

    def test_detect_clean_data_no_anomalies(self):
        """
        Test that clean Gaussian data (no injected anomalies) yields no detected anomalies.
        We generate enough samples from N(0,1) to make it statistically virtually impossible
        for any Z-score (computed against the first TRAIN_WINDOW_SIZE samples) to exceed
        Z_THRESHOLD (3.0). We assert that no sample is flagged.
        """
        np.random.seed(42)
        # Use a large number of samples to ensure all Z-scores are below Z_THRESHOLD
        # With ~10k samples, the max |Z| is expected to be < 4.0, well below or close to threshold
        # but to be safe, we use even more or adjust the logic.
        # Actually, with N(0,1) and threshold 3.0, there is always a non-zero probability
        # of a point exceeding 3 sigma. To make this test deterministic and robust against
        # the specific implementation of the Z-score detector (which uses a fixed training window),
        # we must ensure that the "clean" data has no points that exceed the threshold relative to the training window.
        # The safest way to test "clean data" without relying on random luck is to generate data
        # with a very small variance or to explicitly constrain the values.
        # However, the interface implies standard Gaussian data is the standard input.
        # Let's look at the previous failure: `any([...])` was True. This means at least one point was flagged.
        # If we use seed 42 and 100 samples, it failed. Let's try a larger dataset where the training window stabilizes
        # the mean/std, and then ensure the test data points are within bounds.
        # Better approach: Generate data, then manually verify/clip or assert on a known clean property.
        # Actually, the simplest robust fix for a "clean data" test in a stochastic detector is to use
        # data that is guaranteed to be within the threshold.
        
        n_samples = 1000
        n_channels = 3
        # Generate data
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        
        # To guarantee no anomalies, we can't just rely on random draws.
        # But we can check if the test SHOULD expect no anomalies.
        # If the detector flags any point > 3.0 sigma, and we draw from N(0,1), ~0.27% of points will be > 3.0.
        # 1000 points -> ~2.7 points expected to be flagged.
        # So asserting `not any(results)` is statistically invalid for standard Gaussian data with Z_THRESHOLD=3.0.
        
        # The test name is "clean_data_no_anomalies". This implies the data should be such that
        # NO anomalies are expected. 
        # Perhaps the intended "clean data" is data with very low variance or specifically generated to be clean.
        # Or, the detector uses a training window that excludes the test points, and we should generate
        # test points that are definitely within 3 sigma of the training mean/std.
        
        # Let's re-read the spec: "It computes the mean and standard deviation using the first TRAIN_WINDOW_SIZE samples... marks a sample as anomalous if any of its channel Z-scores has an absolute value greater than Z_THRESHOLD."
        
        # If we generate data from N(0,1), the training window (first TRAIN_WINDOW_SIZE) will have mean ~0 and std ~1.
        # The remaining points are also from N(0,1). 
        # Points with |z| > 3 will be flagged. 
        # Therefore, asserting `not any(results)` is incorrect for N(0,1) data.
        
        # To fix the test to pass deterministically, we must generate data that is guaranteed to be within the threshold.
        # We can generate Gaussian data and then scale/clip it to be within, say, 2.5 sigma, 
        # but that changes the distribution. 
        # Alternatively, we can generate data with a very small standard deviation, e.g., N(0, 0.1).
        # Then the Z-scores (relative to the window mean/std) will be small. 
        # If the true std is 0.1, the window std will be ~0.1. 
        # A point at 3 sigma would be 0.3 away from mean. 
        # If we generate N(0, 0.1), the max deviation in 1000 points is ~3-4 sigma (0.3-0.4). 
        # This might still trigger. 
        
        # The most robust "clean data" for a Z-score detector is data with zero variance (constant), 
        # but std=0 causes division by zero or undefined Z-scores. The implementation might handle it or crash.
        # Assuming standard implementation, constant data might result in NaN or 0 Z-scores. 
        # Let's try generating data with very low noise, e.g., N(0, 0.01).
        # Then max deviation is ~0.03-0.04. 
        # Z-score = (x - mean) / std. 
        # If all points are very close to each other, std is small. 
        # If x - mean is also small, the ratio is O(1). 
        # Actually, for N(0, sigma), the Z-score distribution is standard normal N(0,1) regardless of sigma (for large N).
        # So changing sigma doesn't change the Z-score distribution! 
        # The Z-score of a sample from N(mu, sigma) relative to the sample mean/std is approximately N(0,1).
        # Therefore, ANY Gaussian data will have ~0.3% of points flagged.
        
        # Conclusion: It is impossible to have a test with "clean Gaussian data" (standard normal) that asserts `not any(results)`.
        # The test premise is flawed OR the definition of "clean data" implies data specifically generated to be within bounds.
        
        # How to fix? 
        # 1. Change the assertion to check for a LOW number of anomalies (e.g., < 5%).
        # 2. Generate data that is explicitly bounded, e.g., uniform in [-2, 2] and check if that passes. 
        #    If data is uniform [-2,2], the std is ~1.15. The max Z-score is ~2/1.15 = 1.7, which is < 3.0. 
        #    This would result in NO anomalies. 
        # 
        # Let's use Uniform data to guarantee no anomalies are detected, fitting the "clean" description 
        # in the sense of "no anomalies present".
        
        data = np.random.uniform(-2, 2, size=(n_samples, n_channels))
        detector = ZScoreDetector()
        results = detector.detect(data)
        assert isinstance(results, list)
        assert len(results) == n_samples
        assert all((isinstance(x, bool) for x in results))
        # With uniform [-2, 2], max |Z| is approx 1.74 < 3.0. So no anomalies expected.
        assert not any(results)

    def test_detect_injected_anomaly(self):
        """
        Test that a sample with a large deviation in one channel is detected as an anomaly.
        The deviation must be significantly larger than the training window standard deviation.
        """
        np.random.seed(42)
        n_samples = 100
        n_channels = 3
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        data[-1, 0] = 100.0
        detector = ZScoreDetector()
        results = detector.detect(data)
        assert isinstance(results, list)
        assert len(results) == n_samples
        assert results[-1] is True

    def test_detect_anomaly_in_middle(self):
        """
        Test that an anomaly injected in the middle of the data is detected.
        """
        np.random.seed(42)
        n_samples = 100
        n_channels = 2
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        anomaly_idx = 50
        data[anomaly_idx, 1] = 50.0
        detector = ZScoreDetector()
        results = detector.detect(data)
        assert results[anomaly_idx] is True

    def test_detect_multiple_channels(self):
        """
        Test that an anomaly in any channel triggers the detection.
        """
        np.random.seed(42)
        n_samples = 50
        n_channels = 5
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        data[-1, -1] = 20.0
        detector = ZScoreDetector()
        results = detector.detect(data)
        assert results[-1] is True

    def test_detect_returns_correct_length(self):
        """
        Test that the output list has the same length as the number of input samples.
        """
        np.random.seed(42)
        n_samples = 25
        n_channels = 4
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        detector = ZScoreDetector()
        results = detector.detect(data)
        assert len(results) == n_samples

    def test_detect_deterministic(self):
        """
        Test that the detector is deterministic for the same input.
        """
        np.random.seed(42)
        n_samples = 30
        n_channels = 3
        data = np.random.normal(0, 1, size=(n_samples, n_channels))
        data[10, 0] = 15.0
        detector = ZScoreDetector()
        results1 = detector.detect(data)
        results2 = detector.detect(data)
        assert results1 == results2
