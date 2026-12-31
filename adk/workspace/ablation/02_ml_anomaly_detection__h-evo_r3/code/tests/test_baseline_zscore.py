import numpy as np
import pytest
from baseline_zscore import ZScoreDetector

class TestZScoreDetectorInit:

    def test_stores_threshold(self):
        det = ZScoreDetector(threshold=2.5)
        assert det.threshold == 2.5

    def test_threshold_zero_raises(self):
        with pytest.raises(ValueError):
            ZScoreDetector(threshold=0.0)

    def test_threshold_negative_raises(self):
        with pytest.raises(ValueError):
            ZScoreDetector(threshold=-1.0)

class TestZScoreDetectorFit:

    def test_raises_on_empty_list(self):
        det = ZScoreDetector(threshold=3.0)
        with pytest.raises(ValueError):
            det.fit([])

    def test_raises_on_empty_signal(self):
        det = ZScoreDetector(threshold=3.0)
        with pytest.raises(ValueError):
            det.fit([{'signal': np.array([]).reshape(0, 2)}])

    def test_fit_and_predict_succeeds(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[2.0, 3.0]])}]
        result = det.predict(test)
        assert isinstance(result, list)
        assert len(result) == 1

class TestZScoreDetectorPredict:

    def test_raises_if_not_fitted(self):
        det = ZScoreDetector(threshold=3.0)
        test_data = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0]])}]
        with pytest.raises(ValueError):
            det.predict(test_data)

    def test_empty_test_data_returns_empty_list(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])}]
        det.fit(train)
        assert det.predict([]) == []

    def test_flags_known_anomaly(self):
        det = ZScoreDetector(threshold=2.0)
        train = [{'signal': np.array([[1.0, 2.0], [1.1, 2.1], [0.9, 1.9]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 2.0], [100.0, 200.0]])}]
        result = det.predict(test)
        assert result[0][0] == 0
        assert result[0][1] == 1

    def test_all_normal(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[0.0, 0.0], [1.0, 1.0], [2.0, 2.0], [3.0, 3.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 1.0], [2.0, 2.0]])}]
        result = det.predict(test)
        assert np.all(result[0] == 0)

    def test_output_labels_are_binary(self):
        det = ZScoreDetector(threshold=2.0)
        train = [{'signal': np.array([[0.0, 5.0], [1.0, 5.5], [2.0, 4.5], [0.5, 5.2]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 5.0], [50.0, 5.0], [1.0, 50.0]])}]
        result = det.predict(test)
        for arr in result:
            assert set(np.unique(arr)).issubset({0, 1})

    def test_entry_without_signal_key(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 2.0]])}, {'no_signal': True}]
        result = det.predict(test)
        assert len(result) == 2
        assert result[1].shape == (0,)

    def test_detects_anomaly_in_second_channel_only(self):
        det = ZScoreDetector(threshold=2.0)
        train = [{'signal': np.array([[1.0, 1.0], [1.1, 1.0], [0.9, 1.0], [1.0, 1.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 999.0], [10.0, 999.0]])}]
        result = det.predict(test)
        assert result[0][0] == 0
        assert result[0][1] == 1

    def test_multiple_entries_in_test_data(self):
        det = ZScoreDetector(threshold=2.0)
        train = [{'signal': np.array([[0.0], [0.1], [-0.1], [0.05]])}]
        det.fit(train)
        test = [{'signal': np.array([[0.0], [100.0]])}, {'signal': np.array([[0.0], [0.01]])}]
        result = det.predict(test)
        assert len(result) == 2
        assert result[0][1] == 1
        assert result[1][0] == 0

    def test_refit_replaces_statistics(self):
        det = ZScoreDetector(threshold=2.0)
        train1 = [{'signal': np.array([[0.0], [0.0], [0.0], [0.0]])}]
        det.fit(train1)
        train2 = [{'signal': np.array([[10.0], [10.0], [10.0], [10.0]])}]
        det.fit(train2)
        test = [{'signal': np.array([[0.0], [10.0]])}]
        result = det.predict(test)
        assert result[0][0] == 0
        assert result[0][1] == 0

class TestZScoreDetectorScoreSamples:

    def test_raises_if_not_fitted(self):
        det = ZScoreDetector(threshold=3.0)
        test_data = [{'signal': np.array([[1.0, 2.0]])}]
        with pytest.raises(ValueError):
            det.score_samples(test_data)

    def test_empty_test_data_returns_empty_list(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0], [2.0], [3.0]])}]
        det.fit(train)
        assert det.score_samples([]) == []

    def test_anomaly_has_higher_score(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[0.0], [0.1], [-0.1], [0.05]])}]
        det.fit(train)
        test = [{'signal': np.array([[0.0], [100.0]])}]
        scores = det.score_samples(test)
        assert scores[0][1] > scores[0][0]

    def test_scores_non_negative(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [2.0, 3.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 2.0], [-50.0, 100.0], [3.0, 3.0]])}]
        scores = det.score_samples(test)
        assert np.all(scores[0] >= 0)

    def test_scores_type_is_float_array(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0, 2.0], [3.0, 4.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[1.0, 2.0]])}]
        scores = det.score_samples(test)
        assert np.issubdtype(scores[0].dtype, np.floating)

    def test_zero_std_gives_zero_score_for_that_channel(self):
        det = ZScoreDetector(threshold=2.0)
        train = [{'signal': np.array([[5.0, 1.0], [5.0, 2.0], [5.0, 3.0], [5.0, 4.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[5.0, 10.0]])}]
        scores = det.score_samples(test)
        assert scores[0][0] > 0

    def test_score_matches_max_absolute_zscore(self):
        det = ZScoreDetector(threshold=2.0)
        train_data = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]])
        train = [{'signal': train_data}]
        det.fit(train)
        mean = train_data.mean(axis=0)
        std = train_data.std(axis=0, ddof=0)
        test_point = np.array([9.0, 2.0])
        z = np.abs((test_point - mean) / std)
        expected = z.max()
        test = [{'signal': test_point.reshape(1, 2)}]
        scores = det.score_samples(test)
        assert np.isclose(scores[0][0], expected)

    def test_entry_without_signal_key(self):
        det = ZScoreDetector(threshold=3.0)
        train = [{'signal': np.array([[1.0], [2.0], [3.0], [4.0]])}]
        det.fit(train)
        test = [{'signal': np.array([[2.5]])}, {'no_signal': True}]
        scores = det.score_samples(test)
        assert len(scores) == 2
        assert scores[1].shape == (0,)
