import numpy as np
import pytest
from zscore_detector import ZScoreDetector


def test_init_stores_threshold():
    """Constructor stores the threshold attribute."""
    det = ZScoreDetector(threshold=2.5)
    assert det.threshold == 2.5


def test_fit_and_score_detects_anomaly():
    """A sample with extreme row-mean is flagged as anomalous (positive test)."""
    np.random.seed(42)
    X_train = np.random.randn(200, 5)
    det = ZScoreDetector(threshold=2.0)
    det.fit(X_train)
    X_test = np.vstack([X_train[:20], np.array([[10.0] * 5])])
    scores = det.score(X_test)
    assert len(scores) == len(X_test)
    last_index, last_label = scores[-1]
    assert last_index == len(X_test) - 1
    assert last_label == 1


def test_score_returns_correct_structure():
    """score() returns list of (int, int) tuples with correct indices and labels."""
    np.random.seed(0)
    X = np.random.randn(50, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X)
    result = det.score(X)
    assert isinstance(result, list)
    assert len(result) == 50
    for i, (idx, label) in enumerate(result):
        assert idx == i
        assert isinstance(idx, int)
        assert label in (0, 1)
        assert isinstance(label, int)


def test_score_before_fit_raises_runtime_error():
    """Calling score() before fit() raises RuntimeError."""
    det = ZScoreDetector(threshold=2.5)
    X = np.random.randn(10, 3)
    with pytest.raises(RuntimeError):
        det.score(X)


def test_score_per_channel_before_fit_raises_runtime_error():
    """Calling score_per_channel() before fit() raises RuntimeError."""
    det = ZScoreDetector(threshold=2.5)
    X = np.random.randn(10, 3)
    with pytest.raises(RuntimeError):
        det.score_per_channel(X)


def test_score_continuous_before_fit_raises_runtime_error():
    """Calling score_continuous() before fit() raises RuntimeError."""
    det = ZScoreDetector(threshold=2.5)
    X = np.random.randn(10, 3)
    with pytest.raises(RuntimeError):
        det.score_continuous(X)


def test_fit_empty_raises_value_error():
    """Fitting with zero rows raises ValueError."""
    det = ZScoreDetector(threshold=2.5)
    X_empty = np.empty((0, 3))
    with pytest.raises(ValueError):
        det.fit(X_empty)


def test_score_empty_input_returns_empty_list():
    """Scoring an empty array returns an empty list."""
    np.random.seed(1)
    X_train = np.random.randn(50, 3)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_empty = np.empty((0, 3))
    result = det.score(X_empty)
    assert result == []


def test_score_wrong_n_channels_raises_value_error():
    """Score with mismatched number of channels raises ValueError."""
    np.random.seed(2)
    X_train = np.random.randn(50, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_wrong = np.random.randn(10, 5)
    with pytest.raises(ValueError):
        det.score(X_wrong)


def test_score_per_channel_wrong_n_channels_raises_value_error():
    """score_per_channel with mismatched channels raises ValueError."""
    np.random.seed(3)
    X_train = np.random.randn(50, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_wrong = np.random.randn(10, 5)
    with pytest.raises(ValueError):
        det.score_per_channel(X_wrong)


def test_score_continuous_wrong_n_channels_raises_value_error():
    """score_continuous with mismatched channels raises ValueError."""
    np.random.seed(13)
    X_train = np.random.randn(50, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_wrong = np.random.randn(10, 5)
    with pytest.raises(ValueError):
        det.score_continuous(X_wrong)


def test_score_per_channel_shape_and_nonneg():
    """score_per_channel returns correct shape, all non-negative, and matches per-channel Z-score formula."""
    np.random.seed(4)
    n_train, c = (50, 4)
    X_train = np.random.randn(n_train, c)
    X_test = np.array([[0.0, 1.0, -1.0, 2.0], [3.0, -2.0, 0.5, -1.0]])
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    result = det.score_per_channel(X_test)
    assert isinstance(result, np.ndarray)
    assert result.shape == (2, c)
    assert np.all(result >= 0)
    channel_means = np.mean(X_train, axis=0)
    channel_stds = np.std(X_train, axis=0)
    for i in range(2):
        expected = np.abs((X_test[i] - channel_means) / channel_stds)
        assert np.allclose(result[i], expected), f'Row {i}: expected {expected}, got {result[i]}'


def test_score_per_channel_empty_input_shape():
    """score_per_channel with empty input returns shape (0, n_channels)."""
    np.random.seed(5)
    X_train = np.random.randn(50, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_empty = np.empty((0, 4))
    result = det.score_per_channel(X_empty)
    assert isinstance(result, np.ndarray)
    assert result.shape == (0, 4)


def test_score_continuous_shape_dtype_and_values():
    """score_continuous returns a 1-D float64 array with correct per-sample absolute Z-scores."""
    np.random.seed(12)
    n_train, c = (100, 3)
    X_train = np.random.randn(n_train, c)
    X_test = np.array([[0.5, -0.3, 1.2], [3.0, 2.5, -2.0], [0.0, 0.0, 0.0]])
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    result = det.score_continuous(X_test)
    assert isinstance(result, np.ndarray)
    assert result.ndim == 1
    assert result.shape == (3,)
    assert result.dtype == np.float64
    assert np.all(result >= 0)
    row_means_train = np.mean(X_train, axis=1)
    ref_mean = np.mean(row_means_train)
    ref_std = np.std(row_means_train)
    row_means_test = np.mean(X_test, axis=1)
    expected = np.abs((row_means_test - ref_mean) / ref_std)
    assert np.allclose(result, expected)


def test_score_continuous_empty_input():
    """score_continuous with empty input returns empty float64 array of shape (0,)."""
    np.random.seed(11)
    X_train = np.random.randn(50, 3)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_empty = np.empty((0, 3))
    result = det.score_continuous(X_empty)
    assert isinstance(result, np.ndarray)
    assert result.shape == (0,)
    assert result.dtype == np.float64


def test_score_continuous_anomaly_higher_than_normal():
    """An injected extreme anomaly receives a strictly higher continuous score than normal samples (positive test)."""
    np.random.seed(100)
    X_train = np.random.randn(200, 5)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_test = np.vstack([X_train[:10], np.array([[20.0] * 5])])
    scores = det.score_continuous(X_test)
    assert scores.ndim == 1
    assert scores.shape == (11,)
    assert np.all(scores[-1] > scores[:10])


def test_score_threshold_boundary():
    """Samples exactly at threshold are classified as anomalous (>=)."""
    X_train = np.array([[0.0], [0.0], [0.0]])
    threshold = 2.5
    det = ZScoreDetector(threshold=threshold)
    det.fit(X_train)
    x_boundary = np.array([[threshold * 1e-08]])
    result = det.score(x_boundary)
    assert result[0][1] == 1


def test_score_normal_samples_not_flagged():
    """Samples drawn from the same distribution as training are mostly not flagged."""
    np.random.seed(10)
    X_train = np.random.randn(500, 6)
    det = ZScoreDetector(threshold=3.0)
    det.fit(X_train)
    X_test = np.random.randn(500, 6)
    result = det.score(X_test)
    labels = [lbl for _, lbl in result]
    anomaly_rate = sum(labels) / len(labels)
    assert anomaly_rate < 0.05


def test_refit_replaces_statistics():
    """Calling fit a second time replaces previously stored statistics."""
    np.random.seed(6)
    X1 = np.random.randn(100, 3)
    X2 = np.random.randn(100, 3) + 10.0
    det = ZScoreDetector(threshold=2.0)
    det.fit(X1)
    scores_after_first = det.score(X2)
    det.fit(X2)
    scores_after_second = det.score(X2)
    labels_first = [lbl for _, lbl in scores_after_first]
    labels_second = [lbl for _, lbl in scores_after_second]
    assert sum(labels_first) > sum(labels_second)


def test_score_deterministic():
    """Same input with same fitted model always produces the same labels."""
    np.random.seed(7)
    X_train = np.random.randn(100, 4)
    X_test = np.random.randn(20, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    result1 = det.score(X_test)
    result2 = det.score(X_test)
    assert result1 == result2


def test_score_continuous_deterministic():
    """Same input with same fitted model always produces the same continuous scores."""
    np.random.seed(14)
    X_train = np.random.randn(100, 4)
    X_test = np.random.randn(20, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    result1 = det.score_continuous(X_test)
    result2 = det.score_continuous(X_test)
    assert np.array_equal(result1, result2)


def test_score_continuous_consistent_with_score():
    """score_continuous values and score labels are consistent at the threshold boundary."""
    np.random.seed(15)
    X_train = np.random.randn(200, 4)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_test = np.vstack([X_train[:50], np.array([[15.0] * 4])])
    labels = det.score(X_test)
    continuous = det.score_continuous(X_test)
    for i, (_, label) in enumerate(labels):
        if label == 1:
            assert continuous[i] >= det.threshold - 1e-12
        else:
            assert continuous[i] < det.threshold + 1e-12


def test_init_stores_different_thresholds():
    """Constructor stores various threshold values correctly."""
    for t in [2.0, 2.5, 3.0, 1.5]:
        det = ZScoreDetector(threshold=t)
        assert det.threshold == t
        assert isinstance(det.threshold, float)


def test_score_continuous_single_row():
    """score_continuous works with a single-row input."""
    np.random.seed(16)
    X_train = np.random.randn(100, 3)
    det = ZScoreDetector(threshold=2.5)
    det.fit(X_train)
    X_single = np.array([[1.0, 2.0, 3.0]])
    result = det.score_continuous(X_single)
    assert isinstance(result, np.ndarray)
    assert result.shape == (1,)
    assert result.dtype == np.float64
    assert np.all(result >= 0)
