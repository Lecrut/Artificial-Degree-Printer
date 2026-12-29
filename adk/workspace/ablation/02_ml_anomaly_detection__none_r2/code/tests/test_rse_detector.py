import pytest
import numpy as np
from rse_detector import RSEDetector, RSE_AGGREGATION_PERCENTILE, RSE_CALIBRATION_PERCENTILE
from parameters import RSE_N_SUBSPACES, RSE_SUBSPACE_DIM


class TestRSEDetectorInit:

    def test_default_attributes(self):
        det = RSEDetector()
        assert det.n_subspaces == RSE_N_SUBSPACES
        assert det.subspace_dim == RSE_SUBSPACE_DIM
        assert det.aggregation_percentile == RSE_AGGREGATION_PERCENTILE
        assert det.calibration_percentile == RSE_CALIBRATION_PERCENTILE

    def test_custom_parameters(self):
        det = RSEDetector(
            n_subspaces=10, subspace_dim=4,
            aggregation_percentile=75.0, calibration_percentile=90.0,
        )
        assert det.n_subspaces == 10
        assert det.subspace_dim == 4
        assert det.aggregation_percentile == 75.0
        assert det.calibration_percentile == 90.0


class TestRSEDetectorFit:

    def test_fit_returns_none(self):
        det = RSEDetector(n_subspaces=5, subspace_dim=2)
        train_data = np.random.RandomState(1).rand(20, 4)
        result = det.fit(train_data)
        assert result is None

    def test_fit_replaces_state(self):
        det = RSEDetector(n_subspaces=5, subspace_dim=2)
        rng = np.random.RandomState(2)
        data1 = rng.randn(30, 4)
        det.fit(data1)
        pred_before = det.predict(data1)
        data2 = rng.randn(30, 4) * 10 + 50
        det.fit(data2)
        pred_after_same = det.predict(data2)
        assert sum(pred_after_same) <= len(data2) * 0.1
        pred_on_data1 = det.predict(data1)
        assert pred_on_data1 != pred_before


class TestRSEDetectorPredict:

    def test_predict_without_fit_raises_runtime_error(self):
        det = RSEDetector()
        data = np.random.RandomState(3).rand(10, 4)
        with pytest.raises(RuntimeError):
            det.predict(data)

    def test_predict_output_type_and_values(self):
        rng = np.random.RandomState(4)
        train_data = rng.randn(50, 6)
        det = RSEDetector(n_subspaces=10, subspace_dim=2)
        det.fit(train_data)
        predictions = det.predict(train_data)
        assert isinstance(predictions, list)
        assert len(predictions) == 50
        assert all(p in (0, 1) for p in predictions)

    def test_predict_clean_data_no_anomalies(self):
        rng = np.random.RandomState(5)
        train_data = rng.randn(100, 6)
        det = RSEDetector(n_subspaces=20, subspace_dim=3, calibration_percentile=95.0)
        det.fit(train_data)
        test_data = rng.randn(30, 6)
        predictions = det.predict(test_data)
        assert sum(predictions) <= 5

    def test_detects_obvious_anomaly(self):
        rng = np.random.RandomState(6)
        train_data = rng.randn(100, 6)
        det = RSEDetector(n_subspaces=20, subspace_dim=3)
        det.fit(train_data)
        anomaly_row = np.full(6, 100.0)
        predictions = det.predict(anomaly_row.reshape(1, 6))
        assert predictions[0] == 1

    def test_detects_majority_of_injected_anomalies(self):
        rng = np.random.RandomState(7)
        train_data = rng.randn(200, 8)
        det = RSEDetector(n_subspaces=20, subspace_dim=3)
        det.fit(train_data)
        n_anomalies = 20
        n_normal = 80
        anomalies = np.full((n_anomalies, 8), 100.0)
        normals = rng.randn(n_normal, 8)
        data = np.vstack([normals, anomalies])
        predictions = det.predict(data)
        anomaly_preds = predictions[n_normal:]
        recall = sum(anomaly_preds) / n_anomalies
        assert recall > 0.5, f"RSE detector should detect most anomalies, got recall={recall}"

    def test_single_row_prediction(self):
        rng = np.random.RandomState(8)
        train_data = rng.randn(50, 4)
        det = RSEDetector(n_subspaces=5, subspace_dim=2)
        det.fit(train_data)
        single = rng.randn(1, 4)
        predictions = det.predict(single)
        assert len(predictions) == 1
        assert predictions[0] in (0, 1)

    def test_deterministic_predictions(self):
        rng = np.random.RandomState(9)
        train_data = rng.randn(80, 5)
        test_data = rng.randn(30, 5)
        det1 = RSEDetector(n_subspaces=15, subspace_dim=3)
        det1.fit(train_data)
        pred1 = det1.predict(test_data)
        det2 = RSEDetector(n_subspaces=15, subspace_dim=3)
        det2.fit(train_data)
        pred2 = det2.predict(test_data)
        assert pred1 == pred2
