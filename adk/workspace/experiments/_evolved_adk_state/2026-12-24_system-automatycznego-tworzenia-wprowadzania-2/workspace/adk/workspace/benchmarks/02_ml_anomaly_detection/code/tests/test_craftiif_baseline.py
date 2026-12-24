import pytest
import numpy as np
from craftiif_baseline import CRAFTIIFBaseline


class TestCRAFTIIFBaselineInit:
    def test_stores_attributes_correctly(self):
        det = CRAFTIIFBaseline(n_projections=3, n_estimators=20, contamination=0.1, random_state=42)
        assert det.n_projections == 3
        assert det.n_estimators == 20
        assert det.contamination == pytest.approx(0.1)
        assert det.random_state == 42

    def test_different_attributes_stored_independently(self):
        det = CRAFTIIFBaseline(n_projections=5, n_estimators=100, contamination=0.05, random_state=7)
        assert det.n_projections == 5
        assert det.n_estimators == 100
        assert det.contamination == pytest.approx(0.05)
        assert det.random_state == 7


class TestCRAFTIIFBaselineRuntimeErrors:
    def test_score_raises_runtime_error_without_fit(self):
        det = CRAFTIIFBaseline(n_projections=2, n_estimators=10, contamination=0.1, random_state=42)
        data = np.random.RandomState(0).rand(10, 3)
        with pytest.raises(RuntimeError):
            det.score(data)

    def test_predict_raises_runtime_error_without_fit(self):
        det = CRAFTIIFBaseline(n_projections=2, n_estimators=10, contamination=0.1, random_state=42)
        data = np.random.RandomState(0).rand(10, 3)
        with pytest.raises(RuntimeError):
            det.predict(data, threshold=0.5)


class TestCRAFTIIFBaselineOutputShape:
    @pytest.fixture
    def fitted_detector(self):
        det = CRAFTIIFBaseline(n_projections=3, n_estimators=10, contamination=0.1, random_state=42)
        rng = np.random.RandomState(42)
        train_data = rng.randn(100, 4)
        det.fit(train_data)
        return det

    def test_score_returns_list_of_correct_length(self, fitted_detector):
        test_data = np.random.RandomState(1).randn(20, 4)
        scores = fitted_detector.score(test_data)
        assert isinstance(scores, list)
        assert len(scores) == 20
        assert all(isinstance(s, float) for s in scores)

    def test_predict_returns_list_of_ints_with_correct_length(self, fitted_detector):
        test_data = np.random.RandomState(1).randn(20, 4)
        labels = fitted_detector.predict(test_data, threshold=0.0)
        assert isinstance(labels, list)
        assert len(labels) == 20
        assert all(lbl in (0, 1) for lbl in labels)


class TestCRAFTIIFBaselineEdgeCases:
    def test_score_returns_empty_list_for_empty_input(self):
        det = CRAFTIIFBaseline(n_projections=2, n_estimators=10, contamination=0.1, random_state=42)
        train_data = np.random.RandomState(42).randn(50, 3)
        det.fit(train_data)
        empty_data = np.empty((0, 3))
        scores = det.score(empty_data)
        assert scores == []

    def test_predict_returns_empty_list_for_empty_input(self):
        det = CRAFTIIFBaseline(n_projections=2, n_estimators=10, contamination=0.1, random_state=42)
        train_data = np.random.RandomState(42).randn(50, 3)
        det.fit(train_data)
        empty_data = np.empty((0, 3))
        labels = det.predict(empty_data, threshold=0.5)
        assert labels == []


class TestCRAFTIIFBaselineReproducibility:
    def test_same_seed_produces_identical_scores(self):
        rng = np.random.RandomState(0)
        train_data = rng.randn(80, 3)
        test_data = rng.randn(20, 3)

        det1 = CRAFTIIFBaseline(n_projections=3, n_estimators=15, contamination=0.1, random_state=42)
        det1.fit(train_data)
        scores1 = det1.score(test_data)

        det2 = CRAFTIIFBaseline(n_projections=3, n_estimators=15, contamination=0.1, random_state=42)
        det2.fit(train_data)
        scores2 = det2.score(test_data)

        assert scores1 == scores2

    def test_different_seed_produces_different_scores(self):
        rng = np.random.RandomState(0)
        train_data = rng.randn(80, 3)
        test_data = rng.randn(20, 3)

        det1 = CRAFTIIFBaseline(n_projections=3, n_estimators=15, contamination=0.1, random_state=42)
        det1.fit(train_data)
        scores1 = det1.score(test_data)

        det2 = CRAFTIIFBaseline(n_projections=3, n_estimators=15, contamination=0.1, random_state=99)
        det2.fit(train_data)
        scores2 = det2.score(test_data)

        assert scores1 != scores2


class TestCRAFTIIFBaselineAnomalyDetection:
    def test_detects_obvious_anomalies_with_low_threshold(self):
        rng = np.random.RandomState(42)
        train_data = rng.randn(100, 3)
        det = CRAFTIIFBaseline(n_projections=5, n_estimators=30, contamination=0.05, random_state=42)
        det.fit(train_data)

        normal_data = rng.randn(30, 3)
        anomaly_data = rng.randn(10, 3) * 5 + 10
        test_data = np.vstack([normal_data, anomaly_data])

        normal_scores = det.score(normal_data)
        anomaly_scores = det.score(anomaly_data)

        mean_normal = float(np.mean(normal_scores))
        mean_anomaly = float(np.mean(anomaly_scores))
        assert mean_anomaly > mean_normal

    def test_predict_with_very_low_threshold_labels_most_as_anomaly(self):
        rng = np.random.RandomState(42)
        train_data = rng.randn(100, 3)
        det = CRAFTIIFBaseline(n_projections=3, n_estimators=20, contamination=0.1, random_state=42)
        det.fit(train_data)

        test_data = rng.randn(50, 3)
        labels = det.predict(test_data, threshold=-1e9)
        assert all(lbl == 1 for lbl in labels)

    def test_predict_with_very_high_threshold_labels_most_as_normal(self):
        rng = np.random.RandomState(42)
        train_data = rng.randn(100, 3)
        det = CRAFTIIFBaseline(n_projections=3, n_estimators=20, contamination=0.1, random_state=42)
        det.fit(train_data)

        test_data = rng.randn(50, 3)
        labels = det.predict(test_data, threshold=1e9)
        assert all(lbl == 0 for lbl in labels)
