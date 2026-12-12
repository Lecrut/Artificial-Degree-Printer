import pytest
import numpy as np
from zscore_baseline import ZScoreDetector

def test_init_stores_threshold():
    """Constructor accepts a threshold without error."""
    det = ZScoreDetector(threshold=2.5)
    assert det is not None

def test_detect_empty_data():
    """Empty data (0 rows) returns an empty list."""
    det = ZScoreDetector(threshold=3.0)
    data = np.empty((0, 4))
    result = det.detect(data)
    assert result == []

def test_score_empty_data():
    """Empty data (0 rows) returns an empty list."""
    det = ZScoreDetector()
    data = np.empty((0, 4))
    result = det.score(data)
    assert result == []

def test_detect_known_anomaly():
    """A single extreme spike on one channel is flagged; other points are not."""
    rng = np.random.default_rng(0)
    n, ch = (100, 2)
    data = rng.standard_normal((n, ch))
    spike_idx = 50
    data[spike_idx, 0] = 100.0
    det = ZScoreDetector(threshold=3.0)
    result = det.detect(data)
    assert result[spike_idx] == 1
    assert len(result) == n
    for i in range(n):
        if i != spike_idx:
            assert result[i] == 0

def test_detect_constant_channel_no_anomaly():
    """A channel where all values are identical (std=0) contributes no anomalies."""
    rng = np.random.default_rng(1)
    n, ch = (100, 3)
    data = rng.standard_normal((n, ch))
    data[:, 1] = 5.0
    det = ZScoreDetector(threshold=3.0)
    result_full = det.detect(data)
    data_reduced = np.delete(data, 1, axis=1)
    result_reduced = det.detect(data_reduced)
    assert result_full == result_reduced

def test_detect_constant_all_channels():
    """If all channels are constant, no anomalies are flagged."""
    n, ch = (50, 3)
    data = np.ones((n, ch)) * 7.0
    det = ZScoreDetector(threshold=2.0)
    result = det.detect(data)
    assert result == [0] * n

def test_detect_threshold_override():
    """Calling detect with a lower threshold flags more points than a higher threshold."""
    rng = np.random.default_rng(2)
    n, ch = (200, 2)
    data = rng.standard_normal((n, ch))
    det = ZScoreDetector(threshold=5.0)
    result_high = det.detect(data, threshold=5.0)
    result_low = det.detect(data, threshold=1.0)
    assert sum(result_low) >= sum(result_high)

def test_score_all_nonnegative():
    """All returned scores are non-negative floats."""
    rng = np.random.default_rng(3)
    n, ch = (100, 4)
    data = rng.standard_normal((n, ch))
    det = ZScoreDetector()
    result = det.score(data)
    assert len(result) == n
    assert all((isinstance(s, float) and s >= 0.0 for s in result))

def test_score_matches_max_zscore():
    """Score equals the max absolute Z-score across channels per time point (computed independently)."""
    rng = np.random.default_rng(42)
    n, ch = (80, 3)
    data = rng.standard_normal((n, ch))
    det = ZScoreDetector()
    result = det.score(data)
    for t in range(n):
        row = data[t]
        max_abs_z = 0.0
        for c in range(ch):
            col = data[:, c]
            mean = np.mean(col)
            std = np.std(col, ddof=0)
            if std == 0:
                continue
            z = abs((row[c] - mean) / std)
            max_abs_z = max(max_abs_z, z)
        assert np.isclose(result[t], max_abs_z, atol=1e-10)

def test_score_constant_channel_contributes_zero():
    """A constant channel contributes Z-score 0 to every time point."""
    rng = np.random.default_rng(7)
    n, ch = (60, 2)
    data = rng.standard_normal((n, ch))
    data[:, 1] = 3.14
    det = ZScoreDetector()
    result = det.score(data)
    col0 = data[:, 0]
    mean0 = np.mean(col0)
    std0 = np.std(col0, ddof=0)
    max_z0 = 0.0
    for t in range(n):
        z0 = abs((data[t, 0] - mean0) / std0)
        max_z0 = max(max_z0, z0)
        assert result[t] >= z0 - 1e-10, f'Score at t={t} is {result[t]}, expected at least {z0}'
    assert np.isclose(max(result), max_z0, atol=1e-10)

def test_detect_return_values_binary():
    """detect() returns a list containing only 0 and 1."""
    rng = np.random.default_rng(10)
    n, ch = (150, 3)
    data = rng.standard_normal((n, ch))
    det = ZScoreDetector(threshold=2.0)
    result = det.detect(data)
    assert len(result) == n
    assert all((v in (0, 1) for v in result))
