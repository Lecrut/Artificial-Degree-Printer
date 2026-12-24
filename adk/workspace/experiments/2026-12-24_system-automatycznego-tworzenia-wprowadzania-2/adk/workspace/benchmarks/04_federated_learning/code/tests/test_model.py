import pytest
import numpy as np
from model import LogisticRegression

def test_init_zero_weights():
    model = LogisticRegression(3, 4)
    assert model.W.shape == (3, 4)
    assert model.b.shape == (4,)
    assert np.array_equal(model.W, np.zeros((3, 4)))
    assert np.array_equal(model.b, np.zeros(4))

def test_predict_shape_and_range():
    model = LogisticRegression(5, 3)
    rng = np.random.default_rng(42)
    X = rng.standard_normal((20, 5)).tolist()
    preds = model.predict(X)
    assert isinstance(preds, list)
    assert len(preds) == 20
    assert all((isinstance(p, (int, np.integer)) for p in preds))
    assert all((0 <= p <= 2 for p in preds))

def test_predict_empty_returns_empty_list():
    model = LogisticRegression(4, 3)
    assert model.predict([]) == []

def test_predict_argmax_of_logits():
    n_features, n_classes = (4, 3)
    model = LogisticRegression(n_features, n_classes)
    rng = np.random.default_rng(7)
    X = rng.standard_normal((10, n_features))
    W = rng.standard_normal((n_features, n_classes))
    b = rng.standard_normal(n_classes)
    model.W = W.copy()
    model.b = b.copy()
    logits = X @ W + b
    expected = np.argmax(logits, axis=1).tolist()
    assert model.predict(X.tolist()) == expected

def test_loss_nonnegative():
    model = LogisticRegression(3, 2)
    rng = np.random.default_rng(99)
    X = rng.standard_normal((50, 3)).tolist()
    y = rng.integers(0, 2, size=50).tolist()
    assert model.loss(X, y) >= 0.0

def test_loss_empty_returns_zero():
    model = LogisticRegression(3, 2)
    assert model.loss([], []) == 0.0

def test_loss_decreases_after_training():
    n_features, n_classes = (3, 2)
    model = LogisticRegression(n_features, n_classes)
    rng = np.random.default_rng(0)
    X = rng.standard_normal((100, n_features)).tolist()
    true_W = np.array([[1.0, -1.0], [0.5, 0.5], [-0.3, 0.8]])
    true_b = np.array([0.2, -0.1])
    logits = np.array(X) @ true_W + true_b
    y = np.argmax(logits, axis=1).tolist()
    loss_before = model.loss(X, y)
    W_global = np.zeros((n_features, n_classes)).tolist()
    model.local_train(X, y, W_global, mu=0.0, lr=0.5, epochs=30, batch_size=32, rng=rng)
    loss_after = model.loss(X, y)
    assert loss_after < loss_before

def test_local_train_returns_correct_shape():
    n_features, n_classes = (4, 3)
    model = LogisticRegression(n_features, n_classes)
    rng = np.random.default_rng(1)
    X = rng.standard_normal((50, n_features)).tolist()
    y = rng.integers(0, n_classes, size=50).tolist()
    W_global = np.zeros((n_features, n_classes)).tolist()
    result = model.local_train(X, y, W_global, mu=0.0, lr=0.01, epochs=2, batch_size=16, rng=rng)
    result_arr = np.asarray(result)
    assert result_arr.shape == (n_features, n_classes)

def test_local_train_mutates_weights():
    n_features, n_classes = (3, 2)
    model = LogisticRegression(n_features, n_classes)
    W_before = model.W.copy()
    rng = np.random.default_rng(2)
    X = rng.standard_normal((40, n_features)).tolist()
    y = rng.integers(0, n_classes, size=40).tolist()
    W_global = np.zeros((n_features, n_classes)).tolist()
    model.local_train(X, y, W_global, mu=0.0, lr=0.1, epochs=5, batch_size=16, rng=rng)
    assert not np.array_equal(model.W, W_before)

def test_local_train_empty_returns_unchanged():
    n_features, n_classes = (3, 2)
    model = LogisticRegression(n_features, n_classes)
    W_before = model.W.copy()
    b_before = model.b.copy()
    rng = np.random.default_rng(3)
    W_global = np.zeros((n_features, n_classes)).tolist()
    result = model.local_train([], [], W_global, mu=0.1, lr=0.01, epochs=5, batch_size=16, rng=rng)
    assert np.array_equal(result, W_before)
    assert np.array_equal(model.W, W_before)
    assert np.array_equal(model.b, b_before)

def test_local_train_mu0_differs_from_mu_positive():
    n_features, n_classes = (3, 2)
    rng = np.random.default_rng(10)
    X = rng.standard_normal((60, n_features)).tolist()
    y = rng.integers(0, n_classes, size=60).tolist()
    W_global = rng.standard_normal((n_features, n_classes)) * 0.5
    model_a = LogisticRegression(n_features, n_classes)
    rng_a = np.random.default_rng(10)
    w_a = model_a.local_train(X, y, W_global.tolist(), mu=0.0, lr=0.1, epochs=5, batch_size=16, rng=rng_a)
    model_b = LogisticRegression(n_features, n_classes)
    rng_b = np.random.default_rng(10)
    w_b = model_b.local_train(X, y, W_global.tolist(), mu=1.0, lr=0.1, epochs=5, batch_size=16, rng=rng_b)
    assert not np.allclose(w_a, w_b, atol=1e-06)

def test_copy_weights_length_and_independence():
    n_features, n_classes = (3, 4)
    model = LogisticRegression(n_features, n_classes)
    model.W = np.ones((n_features, n_classes))
    model.b = np.array([1.0, 2.0, 3.0, 4.0])
    flat = model.copy_weights()
    expected_len = n_features * n_classes + n_classes
    assert len(flat) == expected_len
    flat[0] = 999.0
    assert model.W[0, 0] == 1.0

def test_set_weights_restores_state():
    n_features, n_classes = (3, 2)
    model = LogisticRegression(n_features, n_classes)
    rng = np.random.default_rng(11)
    W_vals = rng.standard_normal((n_features, n_classes)).tolist()
    b_vals = rng.standard_normal(n_classes).tolist()
    flat = [w for row in W_vals for w in row] + b_vals
    model.set_weights(flat)
    assert np.allclose(model.W, np.array(W_vals))
    assert np.allclose(model.b, np.array(b_vals))

def test_copy_and_set_weights_roundtrip():
    n_features, n_classes = (5, 3)
    model = LogisticRegression(n_features, n_classes)
    rng = np.random.default_rng(12)
    W_vals = rng.standard_normal((n_features, n_classes))
    b_vals = rng.standard_normal(n_classes)
    model.W = W_vals.copy()
    model.b = b_vals.copy()
    flat = model.copy_weights()
    new_model = LogisticRegression(n_features, n_classes)
    new_model.set_weights(flat)
    assert np.array_equal(new_model.W, model.W)
    assert np.array_equal(new_model.b, model.b)

def test_set_weights_wrong_length_raises_valueerror():
    model = LogisticRegression(3, 2)
    flat = [0.0] * 5
    with pytest.raises(ValueError):
        model.set_weights(flat)
