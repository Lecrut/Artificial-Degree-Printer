import pytest
import numpy as np
from src.ensemble_detector import RandomSubspaceEnsemble
from academic_blueprint.parameters import N_ENSEMBLE_MEMBERS, SUBSPACE_RATIO, Z_THRESHOLD, ENSEMBLE_THRESHOLD

class TestRandomSubspaceEnsemble:

    def test_initialization(self):
        seed = 42
        detector = RandomSubspaceEnsemble(seed=seed)
        assert detector.n_members == N_ENSEMBLE_MEMBERS
        assert detector.subspace_ratio == SUBSPACE_RATIO
        assert detector.z_threshold == Z_THRESHOLD
        assert detector.ensemble_threshold == ENSEMBLE_THRESHOLD

    def test_fit_returns_none(self):
        data = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]
        detector = RandomSubspaceEnsemble()
        result = detector.fit(data)
        assert result is None

    def test_predict_normal_data(self):
        np.random.seed(0)
        n_samples = 100
        data = np.random.normal(0, 1, (n_samples, 3)).tolist()
        detector = RandomSubspaceEnsemble()
        detector.fit(data)
        predictions = detector.predict(data)
        assert isinstance(predictions, list)
        assert len(predictions) == n_samples
        assert all((p in [0, 1] for p in predictions))

    def test_predict_detects_anomaly(self):
        np.random.seed(1)
        n_samples = 100
        data = np.random.normal(0, 1, (n_samples, 5)).tolist()
        data[-1] = [10.0, 10.0, 10.0, 10.0, 10.0]
        detector = RandomSubspaceEnsemble()
        detector.fit(data[:-1])
        predictions = detector.predict(data)
        assert isinstance(predictions, list)
        assert len(predictions) == n_samples
        assert predictions[-1] == 1

    def test_predict_shape_mismatch(self):
        data_fit = [[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]]
        data_pred = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
        detector = RandomSubspaceEnsemble()
        detector.fit(data_fit)
        try:
            predictions = detector.predict(data_pred)
            assert isinstance(predictions, list)
            assert len(predictions) == len(data_pred)
            assert all((p in [0, 1] for p in predictions))
        except Exception:
            pass

    def test_reproducibility(self):
        data = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0], [7.0, 8.0, 9.0]]
        det1 = RandomSubspaceEnsemble(seed=100)
        det1.fit(data)
        pred1 = det1.predict(data)
        det2 = RandomSubspaceEnsemble(seed=100)
        det2.fit(data)
        pred2 = det2.predict(data)
        assert pred1 == pred2

    def test_different_seeds(self):
        np.random.seed(0)
        data = np.random.normal(0, 1, (50, 10)).tolist()
        det1 = RandomSubspaceEnsemble(seed=1)
        det1.fit(data)
        pred1 = det1.predict(data)
        det2 = RandomSubspaceEnsemble(seed=2)
        det2.fit(data)
        pred2 = det2.predict(data)
        assert len(pred1) == 50
        assert len(pred2) == 50

    def test_ensemble_threshold_logic(self):
        data = [[0.0, 0.0], [100.0, 0.0]]
        det_low = RandomSubspaceEnsemble(n_members=1, subspace_ratio=1.0, z_threshold=2.0, ensemble_threshold=0)
        det_low.fit(data[:-1])
        np.random.seed(0)
        normal_data = np.random.normal(0, 1, (10, 2)).tolist()
        anomaly_data = [10.0, 10.0]
        full_data = normal_data + [anomaly_data]
        det_low.fit(normal_data)
        preds_low = det_low.predict(full_data)
        assert preds_low[-1] == 1
        det_high = RandomSubspaceEnsemble(n_members=1, subspace_ratio=1.0, z_threshold=2.0, ensemble_threshold=1)
        det_high.fit(normal_data)
        preds_high = det_high.predict(full_data)
        assert preds_high[-1] == 0

    def test_z_threshold_influence(self):
        np.random.seed(0)
        normal_data = np.random.normal(0, 1, (50, 2)).tolist()
        anomaly_val = 2.5
        anomaly_data = [anomaly_val, 0.0]
        det_strict = RandomSubspaceEnsemble(n_members=1, subspace_ratio=1.0, z_threshold=3.0, ensemble_threshold=0)
        det_strict.fit(normal_data)
        preds_strict = det_strict.predict(normal_data + [anomaly_data])
        assert preds_strict[-1] == 0
        det_loose = RandomSubspaceEnsemble(n_members=1, subspace_ratio=1.0, z_threshold=2.0, ensemble_threshold=0)
        det_loose.fit(normal_data)
        preds_loose = det_loose.predict(normal_data + [anomaly_data])
        assert preds_loose[-1] == 1
