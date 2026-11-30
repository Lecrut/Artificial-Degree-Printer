import numpy as np
import pytest
import baseline_detector
from baseline_detector import fit, predict, get_scores
from parameters import Z_THRESHOLD

def test_fit_and_predict_normal_data():
    """Test that normal data is classified as normal (0)."""
    rng = np.random.default_rng(42)
    X_fit = rng.normal(0, 1, size=(100, 3))
    y_fit = np.zeros(100)
    fit(X_fit, y_fit)
    X_test = np.array([[0.1, 0.1, 0.1]])
    labels = predict(X_test)
    scores = get_scores(X_test)
    assert isinstance(labels, list)
    assert len(labels) == 1
    assert isinstance(labels[0], int)
    assert scores[0] < Z_THRESHOLD
    assert labels[0] == 0

def test_fit_and_predict_anomalous_data():
    """Test that clearly anomalous data is detected (1)."""
    rng = np.random.default_rng(42)
    X_fit = rng.normal(0, 1, size=(100, 3))
    y_fit = np.zeros(100)
    fit(X_fit, y_fit)
    X_anom = np.array([[100, 100, 100]])
    labels = predict(X_anom)
    assert isinstance(labels, list)
    assert len(labels) == 1
    assert labels[0] == 1

def test_get_scores_matches_predict():
    """Test that scores correspond to predict decisions based on Z_THRESHOLD."""
    rng = np.random.default_rng(42)
    X_fit = rng.normal(0, 1, size=(100, 3))
    y_fit = np.zeros(100)
    fit(X_fit, y_fit)
    X_test = rng.normal(0, 1, size=(10, 3))
    labels = predict(X_test)
    scores = get_scores(X_test)
    assert isinstance(scores, list)
    assert len(scores) == 10
    assert all((isinstance(s, float) for s in scores))
    for i in range(10):
        if scores[i] > Z_THRESHOLD:
            assert labels[i] == 1
        else:
            assert labels[i] == 0

def test_constant_channel_variance():
    """Test handling of zero variance channels (std set to 1.0)."""
    rng = np.random.default_rng(42)
    X_fit = np.zeros((100, 2))
    X_fit[:, 0] = 5.0
    X_fit[:, 1] = rng.normal(0, 1, 100)
    y_fit = np.zeros(100)
    fit(X_fit, y_fit)
    X_test = np.array([[5.0, 0.5]])
    labels = predict(X_test)
    scores = get_scores(X_test)
    assert labels[0] == 0
    assert scores[0] < Z_THRESHOLD

def test_output_shapes_and_types():
    """Verify output types and shapes for predict and get_scores."""
    rng = np.random.default_rng(0)
    X_fit = rng.normal(0, 1, size=(20, 4))
    y_fit = np.zeros(20)
    fit(X_fit, y_fit)
    X_test = rng.normal(0, 1, size=(5, 4))
    pred = predict(X_test)
    scores = get_scores(X_test)
    assert len(pred) == 5
    assert len(scores) == 5
    assert all((isinstance(x, int) for x in pred))
    assert all((isinstance(x, float) for x in scores))
