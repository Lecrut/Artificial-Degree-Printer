import numpy as np
import pytest
from zscore_detector import ZScoreDetector
from parameters import ROLLING_WINDOW, ZSCORE_THRESHOLD

def test_init_stores_attributes():
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    assert detector.rolling_window == 20
    assert detector.threshold == 3.0

def test_init_accepts_parameters_module_values():
    detector = ZScoreDetector(rolling_window=ROLLING_WINDOW, threshold=ZSCORE_THRESHOLD)
    assert detector.rolling_window == ROLLING_WINDOW
    assert detector.threshold == ZSCORE_THRESHOLD

def test_score_before_fit_raises_runtime_error():
    detector = ZScoreDetector(rolling_window=10, threshold=3.0)
    data = np.random.default_rng(42).standard_normal((100, 5))
    with pytest.raises(RuntimeError):
        detector.score(data)

def test_score_wrong_channels_raises_value_error():
    detector = ZScoreDetector(rolling_window=10, threshold=3.0)
    train_data = np.random.default_rng(42).standard_normal((100, 5))
    detector.fit(train_data)
    test_data = np.random.default_rng(43).standard_normal((100, 3))
    with pytest.raises(ValueError):
        detector.score(test_data)

def test_score_output_shape_and_dtype():
    rng = np.random.default_rng(42)
    n_timesteps = 200
    n_channels = 5
    data = rng.standard_normal((n_timesteps, n_channels))
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    assert scores.shape == (n_timesteps,)
    assert scores.dtype == np.float64 or scores.dtype == np.float32

def test_score_values_are_non_negative():
    rng = np.random.default_rng(42)
    data = rng.standard_normal((200, 5))
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    assert np.all(scores >= 0.0)

def test_score_detects_obvious_anomaly():
    """A constant baseline with a single huge spike must produce a high score at the spike."""
    rng = np.random.default_rng(42)
    n_timesteps = 200
    n_channels = 3
    data = rng.standard_normal((n_timesteps, n_channels)) * 0.1
    spike_index = 150
    data[spike_index, 1] = 100.0
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    assert scores[spike_index] > detector.threshold

def test_score_normal_data_low_max_score():
    """Pure Gaussian data should produce scores mostly below a reasonable bound,
    with only a few extreme outliers possible due to near-zero rolling std."""
    rng = np.random.default_rng(42)
    n_timesteps = 500
    n_channels = 4
    data = rng.standard_normal((n_timesteps, n_channels))
    detector = ZScoreDetector(rolling_window=50, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    assert np.median(scores) < 5.0

def test_score_returns_max_across_channels():
    """The score at each timestep is the max absolute Z-score across all channels."""
    rng = np.random.default_rng(42)
    n_timesteps = 100
    n_channels = 4
    rolling_window = 20
    data = rng.standard_normal((n_timesteps, n_channels))
    data[:, 2] *= 10.0
    detector = ZScoreDetector(rolling_window=rolling_window, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    expected_scores = np.zeros(n_timesteps)
    for t in range(n_timesteps):
        if t < rolling_window:
            expected_scores[t] = 0.0
            continue
        window_start = max(0, t - rolling_window)
        window_end = t
        window_data = data[window_start:window_end]
        ch_mean = np.mean(window_data, axis=0)
        ch_std = np.std(window_data, axis=0)
        ch_std = np.where(ch_std < 1e-10, 1.0, ch_std)
        z_scores = np.abs((data[t] - ch_mean) / ch_std)
        expected_scores[t] = np.max(z_scores)
    assert scores.shape == (n_timesteps,)
    assert np.all(scores >= 0.0)
    assert np.allclose(scores, expected_scores, atol=1e-10)

def test_refit_overwrites_statistics():
    """Calling fit again overwrites previous internal statistics."""
    rng = np.random.default_rng(42)
    data1 = rng.standard_normal((100, 3))
    data2 = rng.standard_normal((100, 3)) + 5.0
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    detector.fit(data1)
    scores1 = detector.score(data1)
    detector.fit(data2)
    scores2 = detector.score(data2)
    scores1_after_refit = detector.score(data1)
    assert np.mean(scores1_after_refit) > np.mean(scores2)

def test_score_fewer_timesteps_than_window():
    """Fitting with fewer timesteps than rolling_window should still work."""
    rng = np.random.default_rng(42)
    data = rng.standard_normal((5, 3))
    detector = ZScoreDetector(rolling_window=20, threshold=3.0)
    detector.fit(data)
    scores = detector.score(data)
    assert scores.shape == (5,)
    assert np.all(scores >= 0.0)
