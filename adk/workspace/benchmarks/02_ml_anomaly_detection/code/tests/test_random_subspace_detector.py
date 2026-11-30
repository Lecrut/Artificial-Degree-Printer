import pytest
import numpy as np
from random_subspace_detector import RandomSubspaceDetector
from research_parameters import N_ENSEMBLE_MEMBERS, SUBSPACE_FRACTION

class TestRandomSubspaceDetector:
    """Unit tests for the RandomSubspaceDetector class."""

    def test_init_attributes(self):
        """Test that initialization correctly sets the declared attributes."""
        seed = 42
        detector = RandomSubspaceDetector(seed=seed)
        assert detector.seed == seed
        assert isinstance(detector.seed, int)
        # subspace_size should be an integer derived from parameters
        assert isinstance(detector.subspace_size, int)

    def test_detect_returns_list_of_booleans(self):
        """Test that detect returns a list of booleans with the correct length."""
        seed = 0
        detector = RandomSubspaceDetector(seed=seed)
        n_samples = 10
        n_features = 3
        data = [[0.0, 0.0, 0.0] for _ in range(n_samples)]
        result = detector.detect(data)
        assert isinstance(result, list)
        assert len(result) == n_samples
        for flag in result:
            assert isinstance(flag, bool), f'Expected bool, got {type(flag)}'

    def test_detect_detects_injected_anomaly(self):
        """Test that the detector identifies an obvious anomaly."""
        seed = 123
        detector = RandomSubspaceDetector(seed=seed)
        n_samples = 20
        n_features = 5
        data = []
        for i in range(n_samples):
            row = [0.0] * n_features
            if i == n_samples - 1:
                for j in range(n_features):
                    row[j] = 100.0
            data.append(row)
        result = detector.detect(data)
        assert result[-1] is True, f'The injected anomaly at the last index was not detected. Result: {result}'

    def test_detect_clean_data_has_low_false_positive_rate(self):
        """Test that on clean data, most samples are not flagged as anomalies."""
        seed = 99
        detector = RandomSubspaceDetector(seed=seed)
        n_samples = 100
        n_features = 4
        # Use fixed seed for the data generation to ensure reproducibility of the test itself
        np.random.seed(42)
        data = np.random.randn(n_samples, n_features).tolist()
        result = detector.detect(data)
        n_anomalies = sum(1 for flag in result if flag is True)
        assert n_anomalies < 0.2 * n_samples, f'High false positive rate: {n_anomalies}/{n_samples}'

    def test_reproducibility_with_same_seed(self):
        """Test that using the same seed produces the same detection results."""
        seed = 555
        n_samples = 30
        n_features = 6
        data = []
        for i in range(n_samples):
            row = [float(i % 10) / 10.0] * n_features
            if i % 10 == 0:
                row[0] = 10.0
            data.append(row)
        detector1 = RandomSubspaceDetector(seed=seed)
        result1 = detector1.detect(data)
        detector2 = RandomSubspaceDetector(seed=seed)
        result2 = detector2.detect(data)
        assert result1 == result2, 'Detector is not reproducible with the same seed'

    def test_reproducibility_with_different_seed_may_differ(self):
        """Test that different seeds might produce different random subspaces (and potentially different results on borderline data)."""
        seed1 = 1
        seed2 = 2
        detector1 = RandomSubspaceDetector(seed=seed1)
        detector2 = RandomSubspaceDetector(seed=seed2)
        # Create data where some samples are borderline or the subspace selection affects the result
        # We just check that it runs and returns valid structure without asserting specific outcomes
        # as different seeds might lead to different subspace selections and thus different flags.
        data = [[1.0, 2.0], [3.0, 4.0], [100.0, 100.0]]
        r1 = detector1.detect(data)
        r2 = detector2.detect(data)
        assert isinstance(r1, list)
        assert isinstance(r2, list)
