import numpy as np
import pytest
from zscore_baseline import ZScoreDetector, DEFAULT_Z_THRESHOLD, DEFAULT_STD_DEV_EPS


def test_default_z_threshold_is_positive_float():
    assert isinstance(DEFAULT_Z_THRESHOLD, float)
    assert DEFAULT_Z_THRESHOLD > 0


def test_default_std_dev_eps_is_positive_float():
    assert isinstance(DEFAULT_STD_DEV_EPS, float)
    assert DEFAULT_STD_DEV_EPS > 0


def test_default_threshold_attribute():
    det = ZScoreDetector()
    assert det.threshold == DEFAULT_Z_THRESHOLD


def test_custom_threshold_attribute():
    det = ZScoreDetector(threshold=2.5)
    assert det.threshold == 2.5


def test_fit_stores_stats_and_score_normal_low():
    rng = np.random.default_rng(42)
    data = rng.normal(0, 1, size=(500, 3))
    det = ZScoreDetector(threshold=3.0)
    det.fit(data)
    scores = det.score(data)
    assert np.all(scores < 4.0)


def test_score_detects_injected_anomaly():
    rng = np.random.default_rng(123)
    data = rng.normal(0, 1, size=(200, 2))
    det = ZScoreDetector(threshold=3.0)
    det.fit(data)
    test_data = np.array([[15.0, 15.0]])
    scores = det.score(test_data)
    assert scores.shape == (1,)
    assert scores[0] > 3.0


def test_score_returns_float64_shape_n_samples():
    rng = np.random.default_rng(7)
    data = rng.normal(0, 1, size=(100, 4))
    det = ZScoreDetector()
    det.fit(data)
    scores = det.score(data)
    assert scores.dtype == np.float64
    assert scores.shape == (100,)


def test_score_non_negative():
    rng = np.random.default_rng(99)
    data = rng.normal(0, 1, size=(50, 3))
    det = ZScoreDetector()
    det.fit(data)
    scores = det.score(data)
    assert np.all(scores >= 0.0)


def test_score_before_fit_raises_runtime_error():
    det = ZScoreDetector()
    data = np.array([[1.0, 2.0]])
    with pytest.raises(RuntimeError):
        det.score(data)


def test_fit_empty_array_raises_value_error():
    det = ZScoreDetector()
    with pytest.raises(ValueError):
        det.fit(np.empty((0, 3)))


def test_fit_zero_variance_channel_no_division_error():
    data = np.column_stack([np.ones(50), np.arange(50, dtype=float)])
    det = ZScoreDetector()
    det.fit(data)
    scores = det.score(data)
    assert np.all(np.isfinite(scores))


def test_score_empty_returns_empty_float64():
    rng = np.random.default_rng(5)
    data = rng.normal(0, 1, size=(30, 2))
    det = ZScoreDetector()
    det.fit(data)
    scores = det.score(np.empty((0, 2)))
    assert scores.shape == (0,)
    assert scores.dtype == np.float64


def test_fit_overwrites_previous_stats():
    rng = np.random.default_rng(77)
    data_a = rng.normal(0, 1, size=(200, 2))
    data_b = rng.normal(5, 1, size=(200, 2))
    det = ZScoreDetector(threshold=3.0)
    det.fit(data_a)
    det.fit(data_b)
    scores_a = det.score(data_a)
    assert np.mean(scores_a) > 3.0
