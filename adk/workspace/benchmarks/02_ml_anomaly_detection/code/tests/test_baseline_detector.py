import numpy as np
import pytest
from baseline_detector import ZScoreDetector

class TestZScoreDetectorFit:

    def test_fit_sets_fitted_attribute(self):
        det = ZScoreDetector()
        assert det.fitted is False
        signal = [np.array([1.0, 2.0, 3.0])]
        det.fit(signal)
        assert det.fitted is True

    def test_fit_returns_none(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0])]
        result = det.fit(signal)
        assert result is None

    def test_fit_raises_value_error_on_empty_array(self):
        det = ZScoreDetector()
        signal = [np.array([])]
        with pytest.raises(ValueError):
            det.fit(signal)

    def test_fit_multiple_channels(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0])]
        det.fit(signal)
        assert det.fitted is True

class TestZScoreDetectorComputeScores:

    def test_raises_runtime_error_if_not_fitted(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0])]
        with pytest.raises(RuntimeError):
            det.compute_scores(signal)

    def test_returns_correct_length(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0, 4.0, 5.0])]
        det.fit(signal)
        scores = det.compute_scores(signal)
        assert len(scores) == 5

    def test_scores_are_non_negative(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0, 4.0, 5.0])]
        det.fit(signal)
        scores = det.compute_scores(signal)
        for s in scores:
            assert s >= 0.0

    def test_scores_are_floats(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0, 4.0, 5.0])]
        det.fit(signal)
        scores = det.compute_scores(signal)
        for s in scores:
            assert isinstance(s, float)

    def test_normal_data_low_scores(self):
        det = ZScoreDetector()
        signal = [np.array([0.0, 0.1, -0.1, 0.05, -0.05])]
        det.fit(signal)
        scores = det.compute_scores(signal)
        for s in scores:
            assert s < 3.0

    def test_outlier_higher_score_than_normal(self):
        np.random.seed(42)
        normal = np.random.randn(200)
        det = ZScoreDetector()
        det.fit([normal])
        signal_with_outlier = np.array(list(normal) + [100.0])
        signal_with_outlier = signal_with_outlier[:200]
        signal_with_outlier[199] = 100.0
        scores = det.compute_scores([signal_with_outlier])
        max_normal_score = max(scores[:198])
        assert scores[199] > max_normal_score

    def test_zero_std_channel_gives_zero_score(self):
        det = ZScoreDetector()
        constant_signal = np.array([5.0, 5.0, 5.0, 5.0, 5.0])
        det.fit([constant_signal])
        scores = det.compute_scores([constant_signal])
        for s in scores:
            assert s == 0.0

    def test_multi_channel_max_aggregation(self):
        det = ZScoreDetector()
        ch1 = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        ch2 = np.array([0.0, 0.0, 0.0, 0.0, 100.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        det.fit([ch1, ch2])
        scores = det.compute_scores([ch1, ch2])
        assert len(scores) == 10
        assert scores[4] == max(scores)
        assert scores[4] > 0.0

    def test_shape_mismatch_raises_value_error(self):
        det = ZScoreDetector()
        fit_signal = [np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0])]
        det.fit(fit_signal)
        mismatch_signal = [np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0]), np.array([7.0, 8.0, 9.0])]
        with pytest.raises(ValueError):
            det.compute_scores(mismatch_signal)

    def test_channel_count_mismatch_raises_value_error(self):
        det = ZScoreDetector()
        fit_signal = [np.array([1.0, 2.0, 3.0])]
        det.fit(fit_signal)
        extra_signal = [np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0])]
        with pytest.raises(ValueError):
            det.compute_scores(extra_signal)

class TestZScoreDetectorPredict:

    def test_raises_runtime_error_if_not_fitted(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0])]
        with pytest.raises(RuntimeError):
            det.predict(signal, threshold=2.0)

    def test_returns_correct_length(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0, 4.0, 5.0])]
        det.fit(signal)
        result = det.predict(signal, threshold=2.0)
        assert len(result) == 5

    def test_returns_booleans(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0, 4.0, 5.0])]
        det.fit(signal)
        result = det.predict(signal, threshold=2.0)
        for val in result:
            assert isinstance(val, bool)

    def test_high_threshold_fewer_detections(self):
        np.random.seed(123)
        normal = np.random.randn(100)
        det = ZScoreDetector()
        det.fit([normal])
        signal_with_outlier = normal.copy()
        signal_with_outlier[50] = 100.0
        low_thresh = det.predict([signal_with_outlier], threshold=0.5)
        high_thresh = det.predict([signal_with_outlier], threshold=50.0)
        n_low = sum(low_thresh)
        n_high = sum(high_thresh)
        assert n_low >= n_high

    def test_low_threshold_more_detections(self):
        np.random.seed(42)
        normal = np.random.randn(100)
        det = ZScoreDetector()
        det.fit([normal])
        signal_with_outlier = normal.copy()
        signal_with_outlier[30] = 100.0
        result_low = det.predict([signal_with_outlier], threshold=1.0)
        result_high = det.predict([signal_with_outlier], threshold=10.0)
        assert sum(result_low) >= sum(result_high)

    def test_threshold_zero_flags_all_nonzero_scores(self):
        det = ZScoreDetector()
        signal = [np.array([0.0, 1.0, 2.0, 3.0, 4.0])]
        det.fit(signal)
        result = det.predict(signal, threshold=0.0)
        assert all(result)

    def test_very_high_threshold_flags_none(self):
        det = ZScoreDetector()
        signal = [np.array([0.0, 1.0, 2.0, 3.0, 4.0])]
        det.fit(signal)
        result = det.predict(signal, threshold=1000000000.0)
        assert not any(result)

    def test_detects_injected_outlier(self):
        np.random.seed(7)
        normal = np.random.randn(200)
        det = ZScoreDetector()
        det.fit([normal])
        signal = normal.copy()
        anomaly_idx = 150
        signal[anomaly_idx] = 100.0
        labels = det.predict([signal], threshold=3.0)
        assert labels[anomaly_idx] is True
        false_positive_count = sum((labels[i] for i in range(200) if i != anomaly_idx))
        assert false_positive_count < 5

    def test_multi_channel_predict_length(self):
        det = ZScoreDetector()
        signal = [np.array([1.0, 2.0, 3.0]), np.array([4.0, 5.0, 6.0])]
        det.fit(signal)
        result = det.predict(signal, threshold=2.0)
        assert len(result) == 3
        for val in result:
            assert isinstance(val, bool)

    def test_fit_refit_overwrites_statistics(self):
        det = ZScoreDetector()
        signal1 = [np.array([0.0, 0.0, 0.0, 0.0, 0.0])]
        signal2 = [np.array([10.0, 20.0, 30.0, 40.0, 50.0])]
        det.fit(signal1)
        det.fit(signal2)
        scores = det.compute_scores(signal2)
        assert all((s >= 0.0 for s in scores))
        det2 = ZScoreDetector()
        det2.fit(signal1)
        scores_stale = det2.compute_scores(signal2)
        assert scores_stale != scores
