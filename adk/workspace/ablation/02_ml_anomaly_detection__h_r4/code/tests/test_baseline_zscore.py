"""Unit tests for the baseline Z-score anomaly detector (baseline_zscore.detect)."""
import pytest
import numpy as np
from baseline_zscore import detect

class TestEmptyAndSingleton:
    """Edge cases: empty input and single-sample input."""

    def test_empty_returns_empty_list(self):
        result = detect([], 3.0)
        assert isinstance(result, list)
        assert len(result) == 0

    def test_single_sample_returns_zero(self):
        result = detect([[1.0, 2.0, 3.0]], 3.0)
        assert result == [0]

class TestReturnValueProperties:
    """Return type is list of ints with values in {0, 1} and correct length."""

    def test_output_length_matches_input(self):
        X = [[float(i), float(i * 2)] for i in range(20)]
        result = detect(X, 3.0)
        assert len(result) == len(X)

    def test_output_values_binary(self):
        np.random.seed(42)
        X = np.random.randn(50, 3).tolist()
        result = detect(X, 1.0)
        assert all((v in (0, 1) for v in result))

    def test_output_is_list_not_array(self):
        X = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        result = detect(X, 3.0)
        assert isinstance(result, list)

class TestDetectionBehaviour:
    """Positive tests: clear anomalies must be detected, normal data must not."""

    def test_obvious_outlier_detected(self):
        """With 20 normal samples (0-19) and one huge outlier (1000),
        the outlier must be flagged."""
        X = [[float(i)] for i in range(20)]
        X.append([1000.0])
        result = detect(X, 3.0)
        assert result[-1] == 1

    def test_outlier_on_one_channel_only(self):
        """Anomaly in one channel should still trigger detection."""
        X = [[1.0, 1.0, 1.0] for _ in range(20)]
        for i in range(20):
            X[i][0] = 1.0 + 0.01 * (i - 10)
        X.append([100.0, 1.0, 1.0])
        result = detect(X, 3.0)
        assert result[-1] == 1

    def test_all_normal_not_flagged(self):
        """With a very high threshold (e.g. 5.0), samples from a
        symmetric normal distribution should yield no anomalies.
        At threshold 3.0 a few samples from a finite normal sample
        may legitimately exceed 3 population Z-scores, so we use
        a high threshold to ensure none are flagged."""
        np.random.seed(123)
        X = np.random.randn(200, 3).tolist()
        result = detect(X, 5.0)
        assert sum(result) == 0

    def test_majority_of_samples_normal(self):
        """With a few injected outliers, most samples must be unflagged."""
        np.random.seed(99)
        n = 100
        X = np.random.randn(n, 3).tolist()
        for idx in [10, 30, 50]:
            X[idx] = [X[idx][0] + 50, X[idx][1], X[idx][2]]
        result = detect(X, 3.0)
        assert result[10] == 1
        assert result[30] == 1
        assert result[50] == 1
        assert sum(result) < 10

    def test_threshold_controls_sensitivity(self):
        """Lower threshold flags more samples than a high threshold."""
        np.random.seed(77)
        X = np.random.randn(100, 2).tolist()
        result_low = detect(X, 1.0)
        result_high = detect(X, 3.0)
        assert sum(result_low) >= sum(result_high)
        assert sum(result_high) <= sum(result_low)

    def test_at_threshold_not_flagged(self):
        """A sample whose absolute Z-score is exactly the threshold
        should NOT be flagged (strictly exceeds rule)."""
        X = [[-1.0], [1.0]]
        result = detect(X, 1.0)
        assert result == [0, 0]

class TestZeroStdChannel:
    """A channel with zero standard deviation (constant) must not trigger flags."""

    def test_constant_channel_never_triggers(self):
        """Even if other channels are normal, a constant channel alone
        should not cause any flag (its Z-score is 0)."""
        X = [[float(i), 5.0] for i in range(20)]
        result = detect(X, 3.0)
        assert sum(result) == 0

    def test_constant_channel_with_extreme_other_channel(self):
        """Constant channel does not trigger, but a varying channel with
        an outlier does."""
        X = [[float(i), 5.0] for i in range(20)]
        X.append([1000.0, 5.0])
        result = detect(X, 3.0)
        assert result[-1] == 1

class TestDeterminismAndReproducibility:
    """Same input always gives same output."""

    def test_deterministic_output(self):
        np.random.seed(55)
        X = np.random.randn(50, 4).tolist()
        r1 = detect(X, 2.5)
        r2 = detect(X, 2.5)
        assert r1 == r2

class TestMultiChannel:
    """Multi-channel data handled correctly."""

    def test_multichannel_shape(self):
        np.random.seed(42)
        n_samples, n_channels = (30, 5)
        X = np.random.randn(n_samples, n_channels).tolist()
        result = detect(X, 3.0)
        assert len(result) == n_samples

    def test_anomaly_in_last_channel(self):
        """Anomaly injected in the last channel is detected."""
        np.random.seed(88)
        n = 50
        X = np.random.randn(n, 3).tolist()
        X[25] = [X[25][0], X[25][1], 100.0]
        result = detect(X, 3.0)
        assert result[25] == 1
