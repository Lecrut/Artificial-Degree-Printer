import numpy as np
import pytest
from fed_prox.model import LogisticRegression

def _get_model(n_features: int) -> LogisticRegression:
    """Helper to instantiate LogisticRegression with the correct n_features."""
    return LogisticRegression(n_features=n_features)

def test_predict_deterministic_and_shape():
    """Tests that predict returns the correct shape and is deterministic (same input -> same output)."""
    model = _get_model(n_features=2)
    X = np.array([[0.0, 0.0], [1.0, 1.0]])
    weights = np.array([[1.0, 2.0], [2.0, 1.0]])
    bias = np.array([0.0, 0.0])
    pred1 = model.predict(X, weights, bias)
    pred2 = model.predict(X, weights, bias)
    assert pred1.shape == (2,)
    assert pred1.dtype == np.int64
    assert np.array_equal(pred1, pred2)

def test_predict_class_range():
    """Tests that predicted labels are integers in the range [0, n_classes)."""
    model = _get_model(n_features=3)
    X = np.random.rand(10, 3)
    weights = np.random.rand(4, 3)
    bias = np.random.rand(4)
    pred = model.predict(X, weights, bias)
    assert pred.shape == (10,)
    assert pred.min() >= 0
    assert pred.max() < 4

def test_fit_deterministic():
    """Tests that fit with the same inputs and seed produces identical weights and bias."""
    model = _get_model(n_features=2)
    X = np.array([[0.0, 0.0], [1.0, 1.0], [1.0, 0.0], [0.0, 1.0]])
    y = np.array([0, 1, 1, 0])
    w0 = np.array([[0.1, 0.1], [0.1, 0.1]])
    b0 = np.array([0.0, 0.0])
    w1, b1 = model.fit(X, y, w0, b0, lr=0.1, n_epochs=2, batch_size=2, seed=42)
    w2, b2 = model.fit(X, y, w0, b0, lr=0.1, n_epochs=2, batch_size=2, seed=42)
    assert np.allclose(w1, w2)
    assert np.allclose(b1, b2)

def test_fit_shapes_and_training() -> None:
    """Tests that fit returns arrays of the correct shapes and that weights are updated."""
    n_samples = 2
    n_features = 2
    n_classes = 2
    X = np.array([[0.0, 0.0], [1.0, 1.0]])
    y = np.array([0, 1])
    w0 = np.zeros((n_classes, n_features))
    b0 = np.zeros(n_classes)
    model = _get_model(n_features=n_features)
    w_init = np.zeros((n_classes, n_features))
    b_init = np.zeros(n_classes)
    w0 = w_init.copy()
    b0 = b_init.copy()
    model = _get_model(n_features=n_features)
    X = np.array([[0.0, 0.0], [1.0, 1.0]])
    y = np.array([0, 1])
    w_final, b_final = model.fit(X, y, w0, b0, lr=0.1, n_epochs=5, batch_size=2, seed=42)
    assert w_final.shape == (n_classes, n_features)
    assert b_final.shape == (n_classes,)
    assert not np.allclose(w_final, w_init, atol=1e-06)
    preds = model.predict(X, w_final, b_final)
    accuracy = np.mean(preds == y)
    assert accuracy > 0.5, f'Expected at least 0.5 accuracy, got {accuracy}'
