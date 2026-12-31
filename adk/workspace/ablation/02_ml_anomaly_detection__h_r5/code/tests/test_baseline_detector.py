import numpy as np
import pytest
from baseline_detector import ZScoreDetector
from parameters import ZSCORE_THRESHOLD


def test_stores_threshold_as_attribute():
    threshold = 2.5
    detector = ZScoreDetector(threshold=threshold)
    assert detector.threshold == threshold


def test_default_threshold():
    detector = ZScoreDetector()
    assert detector.threshold == ZSCORE_THRESHOLD


def test_fit_raises_on_1d_input():
    detector = ZScoreDetector(threshold=3.0)
    with pytest.raises(ValueError):
        detector.fit(np.array([1.0, 2.0, 3.0]))


def test_fit_raises_on_too_few_timesteps():
    detector = ZScoreDetector(threshold=3.0)
    with pytest.raises(ValueError):
        detector.fit(np.array([[1.0, 2.0]]))


def test_predict_scores_raises_without_fit():
    detector = ZScoreDetector(threshold=3.0)
    with pytest.raises(RuntimeError):
        detector.predict_scores(np.array([[1.0, 2.0], [3.0, 4.0]]))


def test_predict_labels_raises_without_fit():
    detector = ZScoreDetector(threshold=3.0)
    with pytest.raises(RuntimeError):
        detector.predict_labels(np.array([[1.0, 2.0], [3.0, 4.0]]))


def test_predict_scores_raises_on_wrong_channels():
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]))
    with pytest.raises(ValueError):
        detector.predict_scores(np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]))


def test_predict_labels_raises_on_wrong_channels():
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0]]))
    with pytest.raises(ValueError):
        detector.predict_labels(np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]))


def test_predict_scores_shape():
    rng = np.random.default_rng(42)
    train = rng.normal(0, 1, (100, 3))
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    scores = detector.predict_scores(train)
    assert isinstance(scores, np.ndarray)
    assert scores.shape == (100,)


def test_predict_labels_shape_and_values():
    rng = np.random.default_rng(42)
    train = rng.normal(0, 1, (100, 3))
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    labels = detector.predict_labels(train)
    assert isinstance(labels, np.ndarray)
    assert labels.shape == (100,)
    assert set(np.unique(labels)).issubset({0, 1})


def test_scores_detect_large_anomaly():
    rng = np.random.default_rng(0)
    train = rng.normal(0, 1, (200, 2))
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    test = rng.normal(0, 1, (10, 2))
    test[5, 0] = 100.0
    scores = detector.predict_scores(test)
    assert scores[5] > 50.0
    normal_max = max(scores[[i for i in range(10) if i != 5]])
    assert scores[5] > normal_max


def test_labels_flag_clear_anomaly():
    rng = np.random.default_rng(0)
    train = rng.normal(0, 1, (200, 2))
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    test = rng.normal(0, 1, (10, 2))
    test[5, 0] = 100.0
    labels = detector.predict_labels(test)
    assert labels[5] == 1


def test_labels_consistent_with_scores():
    rng = np.random.default_rng(42)
    train = rng.normal(0, 1, (100, 3))
    threshold = 3.0
    detector = ZScoreDetector(threshold=threshold)
    detector.fit(train)
    test = rng.normal(0, 1, (50, 3))
    scores = detector.predict_scores(test)
    labels = detector.predict_labels(test)
    expected = (scores > threshold).astype(int)
    assert np.array_equal(labels, expected)


def test_scores_are_max_abs_zscore():
    train = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0], [7.0, 8.0], [9.0, 10.0]], dtype=float)
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    test = np.array([[3.0, 6.0]], dtype=float)
    scores = detector.predict_scores(test)
    mean_ch0 = np.mean(train[:, 0])
    std_ch0 = np.std(train[:, 0])
    mean_ch1 = np.mean(train[:, 1])
    std_ch1 = np.std(train[:, 1])
    z0 = abs((test[0, 0] - mean_ch0) / std_ch0)
    z1 = abs((test[0, 1] - mean_ch1) / std_ch1)
    expected = max(z0, z1)
    assert np.isclose(scores[0], expected)


def test_zero_std_channel_adds_epsilon():
    """Verify that when a channel has zero standard deviation, epsilon (1e-8) is
    added to the std rather than clamped or replaced. For a constant channel
    with std=0, the Z-score should be |delta| / (0 + 1e-8), which is a very
    large value. If the code clamped to 1.0 instead, the Z-score would be
    |delta| / 1.0 which is much smaller. We distinguish addition from
    clamping by checking the score is approximately delta / 1e-8."""
    epsilon = 1e-8
    # Channel 0: constant value (zero std); Channel 1: varying (non-zero std)
    train = np.array([
        [5.0, 1.0],
        [5.0, 2.0],
        [5.0, 3.0],
        [5.0, 4.0],
        [5.0, 5.0],
    ], dtype=float)
    detector = ZScoreDetector(threshold=3.0)
    detector.fit(train)
    # Test point: channel 0 deviates by delta from the constant
    delta = 1e-6
    test = np.array([[5.0 + delta, 3.0]], dtype=float)
    scores = detector.predict_scores(test)
    mean_ch0 = 5.0
    std_ch0_with_eps = 0.0 + epsilon  # epsilon added
    z0 = abs((test[0, 0] - mean_ch0) / std_ch0_with_eps)
    # Channel 1
    mean_ch1 = np.mean(train[:, 1])
    std_ch1 = np.std(train[:, 1])
    z1 = abs((test[0, 1] - mean_ch1) / std_ch1)
    expected = max(z0, z1)
    # If epsilon is added (not clamped to 1.0), z0 = delta / 1e-8 = 100
    # If std were clamped to 1.0, z0 would be delta / 1.0 = 1e-6
    assert np.isclose(scores[0], expected), (
        f"Score {scores[0]} does not match expected {expected}; "
        f"epsilon may not be added correctly for zero-std channel"
    )