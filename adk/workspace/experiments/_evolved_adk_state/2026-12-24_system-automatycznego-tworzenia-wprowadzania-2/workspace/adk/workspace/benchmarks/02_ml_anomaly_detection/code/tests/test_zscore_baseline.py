import numpy as np
import pytest

from zscore_baseline import ZScoreBaseline


class TestZScoreBaselineAttributes:
    """Tests for attribute storage in __init__."""

    def test_stores_threshold_and_window(self):
        detector = ZScoreBaseline(threshold=2.5, window=30)
        assert detector.threshold == pytest.approx(2.5)
        assert detector.window == 30

    def test_stores_float_threshold_and_int_window(self):
        detector = ZScoreBaseline(threshold=3.0, window=60)
        assert isinstance(detector.threshold, float)
        assert isinstance(detector.window, int)


class TestZScoreBaselineFit:
    """Tests for fit method."""

    def test_fit_stores_statistics_without_error(self):
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.random.RandomState(42).randn(200, 4)
        result = detector.fit(train_data)
        assert result is None

    def test_fit_multiple_times_overwrites(self):
        """Calling fit twice overwrites previous stats; scores from second fit differ."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        rng = np.random.RandomState(0)
        train1 = rng.randn(300, 3)
        train2 = rng.randn(300, 3) + 10.0

        detector.fit(train1)
        scores_first = detector.score(np.array([[100.0, 0.0, 0.0]]))

        detector.fit(train2)
        scores_second = detector.score(np.array([[100.0, 0.0, 0.0]]))

        assert abs(scores_first[0] - scores_second[0]) > 1.0


class TestZScoreBaselineScore:
    """Tests for score method."""

    def test_raises_runtime_error_before_fit(self):
        detector = ZScoreBaseline(threshold=3.0, window=20)
        test_data = np.random.RandomState(1).randn(10, 3)
        with pytest.raises(RuntimeError):
            detector.score(test_data)

    def test_returns_list_of_correct_length(self):
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.random.RandomState(42).randn(200, 5)
        detector.fit(train_data)
        test_data = np.random.RandomState(7).randn(50, 5)
        scores = detector.score(test_data)
        assert isinstance(scores, list)
        assert len(scores) == 50
        assert all(isinstance(s, float) for s in scores)

    def test_scores_are_non_negative(self):
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.random.RandomState(42).randn(200, 4)
        detector.fit(train_data)
        test_data = np.random.RandomState(7).randn(80, 4)
        scores = detector.score(test_data)
        assert all(s >= 0.0 for s in scores)

    def test_normal_data_scores_vs_extreme_score(self):
        """Scores for normal test data are lower than for data with an extreme spike (positive behaviour test)."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.random.RandomState(42).randn(300, 3)
        detector.fit(train_data)

        normal_test = np.random.RandomState(99).randn(50, 3)
        normal_scores = detector.score(normal_test)
        normal_max = max(normal_scores)

        # Inject a large spike in channel 0 at time step 25
        extreme_test = normal_test.copy()
        extreme_test[25, 0] = 50.0
        extreme_scores = detector.score(extreme_test)
        extreme_at_spike = extreme_scores[25]

        assert extreme_at_spike > normal_max * 2

    def test_max_aggregation_across_channels(self):
        """Score should be driven by the channel with the highest absolute Z-score."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        # Create training data where channel 0 has narrow spread and channel 1 has wide spread
        rng = np.random.RandomState(10)
        train_data = np.zeros((500, 2))
        train_data[:, 0] = rng.randn(500) * 0.1  # narrow channel 0
        train_data[:, 1] = rng.randn(500) * 10.0  # wide channel 1
        detector.fit(train_data)

        # Test data with moderate deviation in channel 0 and large deviation in channel 1
        # Channel 0: deviation / 0.1 should be larger Z-score than channel 1: deviation / 10
        test_data = np.array([[1.0, 50.0]])  # Z ~ (1-0)/0.1=10 for ch0, (50-0)/10=5 for ch1
        scores = detector.score(test_data)

        # The score should reflect the max, which should be dominated by channel 0
        # (1.0 - mean_ch0) / std_ch0 ≈ 10
        assert scores[0] > 8.0

    def test_zero_std_channel_no_error(self):
        """A channel with constant values (zero std) should not cause division by zero."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.ones((100, 3))
        train_data[:, 0] = np.random.RandomState(5).randn(100)  # varying channel
        # channels 1 and 2 are constant = 1.0
        detector.fit(train_data)

        test_data = np.array([[2.0, 1.0, 1.0], [0.0, 1.0, 1.0]])
        scores = detector.score(test_data)
        assert len(scores) == 2
        assert all(np.isfinite(s) for s in scores)


class TestZScoreBaselinePredict:
    """Tests for predict method."""

    def test_returns_list_of_ints_of_correct_length(self):
        detector = ZScoreBaseline(threshold=3.0, window=20)
        train_data = np.random.RandomState(42).randn(200, 4)
        detector.fit(train_data)
        test_data = np.random.RandomState(7).randn(60, 4)
        labels = detector.predict(test_data)
        assert isinstance(labels, list)
        assert len(labels) == 60
        assert all(lbl in (0, 1) for lbl in labels)

    def test_predict_with_explicit_threshold_overrides_instance(self):
        """Providing a threshold to predict overrides self.threshold."""
        detector = ZScoreBaseline(threshold=10.0, window=20)
        rng = np.random.RandomState(42)
        train_data = rng.randn(300, 2)
        detector.fit(train_data)

        # Test data with moderate anomaly (Z-score around 4)
        test_data = np.zeros((10, 2))
        test_data[5, :] = 4.0  # likely Z-score ~ 4

        labels_high = detector.predict(test_data, threshold=10.0)
        labels_low = detector.predict(test_data, threshold=1.0)

        assert all(lbl == 0 for lbl in labels_high)
        assert labels_low[5] == 1

    def test_predict_uses_instance_threshold_by_default(self):
        """When threshold is None, the instance threshold is used."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        rng = np.random.RandomState(42)
        train_data = rng.randn(300, 2)
        detector.fit(train_data)

        # Construct a sample with a known Z-score
        extreme_test = np.zeros((5, 2))
        extreme_test[3, :] = 5.0

        labels = detector.predict(extreme_test)
        # Score at step 3 should exceed 3.0
        assert labels[3] == 1

        # With a very high threshold, nothing flagged
        labels_strict = detector.predict(extreme_test, threshold=1000.0)
        assert all(lbl == 0 for lbl in labels_strict)

    def test_detects_injected_anomalies(self):
        """Positive behaviour test: anomalies are flagged."""
        detector = ZScoreBaseline(threshold=3.0, window=20)
        rng = np.random.RandomState(42)
        train_data = rng.randn(500, 3)
        detector.fit(train_data)

        n_test = 100
        test_data = rng.randn(n_test, 3)
        anomaly_indices = [20, 50, 80]
        for idx in anomaly_indices:
            test_data[idx, 1] = 20.0

        labels = detector.predict(test_data)
        for idx in anomaly_indices:
            assert labels[idx] == 1, f"Anomaly at index {idx} not detected"

    def test_normal_data_mostly_not_flagged(self):
        """With a reasonable threshold, normal data should not be flagged."""
        detector = ZScoreBaseline(threshold=4.0, window=20)
        rng = np.random.RandomState(42)
        train_data = rng.randn(500, 3)
        detector.fit(train_data)

        test_data = rng.randn(1000, 3)
        labels = detector.predict(test_data)
        # Most should be 0 (allowing a small fraction)
        assert labels.count(1) < 100
