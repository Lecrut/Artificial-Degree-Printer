import numpy as np

from src.baseline_detector import ZScoreDetector
from src.parameters import Z_THRESHOLD


def test_fit_statistics():
    data = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]])
    det = ZScoreDetector()
    det.fit(data)
    assert det.means.shape == (2,)
    assert det.stds.shape == (2,)
    assert np.allclose(det.means, [4.0, 5.0])
    assert np.allclose(det.stds, [np.std([1, 3, 5, 7]), np.std([2, 4, 6, 8])])


def test_fit_zero_std_epsilon():
    data = np.array([[1.0, 5.0], [1.0, 5.0], [1.0, 5.0]])
    det = ZScoreDetector()
    det.fit(data)
    assert det.stds[0] > 0
    assert det.stds[1] > 0
    assert det.stds[0] < 1.0


def test_predict_normal():
    data = np.array([[0.1, 0.1], [0.2, 0.2], [-0.1, -0.1], [0.0, 0.0]])
    det = ZScoreDetector()
    det.fit(data)
    preds = det.predict(data)
    assert isinstance(preds, list)
    assert len(preds) == 4
    assert all(p == 0 for p in preds)


def test_predict_anomaly():
    np.random.seed(42)
    normal = np.random.randn(100, 3)
    det = ZScoreDetector()
    det.fit(normal)
    
    test_data = normal.copy()
    test_data[0] = [100.0, -100.0, 50.0]
    
    preds = det.predict(test_data)
    assert preds[0] == 1


def test_predict_type():
    np.random.seed(0)
    data = np.random.randn(10, 2)
    det = ZScoreDetector()
    det.fit(data)
    preds = det.predict(data)
    assert isinstance(preds, list)
    assert all(isinstance(p, int) for p in preds)
    assert len(preds) == 10
