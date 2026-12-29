"""Unit tests for model.py — LogisticRegression class."""
import numpy as np
import pytest
from model import LogisticRegression, INIT_STD, EPS


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------


def test_init_std_is_positive_float():
    """INIT_STD is a positive float."""
    assert isinstance(INIT_STD, float)
    assert INIT_STD > 0


def test_eps_is_small_positive_float():
    """EPS is a small positive float used to avoid log(0)."""
    assert isinstance(EPS, float)
    assert EPS > 0
    assert EPS < 1e-6


# ---------------------------------------------------------------------------
# __init__
# ---------------------------------------------------------------------------


def test_init_stores_dimensions():
    """n_features and n_classes attributes match constructor args."""
    nf, nc = 7, 4
    m = LogisticRegression(nf, nc)
    assert m.n_features == nf
    assert m.n_classes == nc


def test_init_W_shape_and_dtype():
    """W has shape (n_classes, n_features) and is float64."""
    nf, nc = 5, 3
    m = LogisticRegression(nf, nc)
    assert m.W.shape == (nc, nf)
    assert m.W.dtype == np.float64


def test_init_b_shape_and_zeros():
    """b has shape (n_classes,) and is initialised to zeros."""
    nf, nc = 6, 4
    m = LogisticRegression(nf, nc)
    assert m.b.shape == (nc,)
    assert np.allclose(m.b, 0.0)


def test_init_W_magnitude_scaled_by_INIT_STD():
    """W entries are sampled from N(0, INIT_STD) — std dev close to INIT_STD."""
    rng = np.random.default_rng(0)
    old_state = np.random.get_state()
    np.random.seed(999)
    m = LogisticRegression(1000, 10)
    np.random.set_state(old_state)
    # The std of W entries should be approximately INIT_STD
    assert abs(float(np.std(m.W)) - INIT_STD) < INIT_STD


# ---------------------------------------------------------------------------
# forward
# ---------------------------------------------------------------------------


def test_forward_shape():
    """forward returns logits of shape (n_samples, n_classes)."""
    m = LogisticRegression(5, 3)
    X = np.random.default_rng(1).standard_normal((20, 5))
    logits = m.forward(X)
    assert logits.shape == (20, 3)


def test_forward_computation():
    """forward computes X @ W.T + b (raw logits, no softmax)."""
    np.random.seed(7)
    m = LogisticRegression(4, 3)
    X = np.random.default_rng(2).standard_normal((10, 4))
    logits = m.forward(X)
    expected = X @ m.W.T + m.b
    assert np.allclose(logits, expected)


def test_forward_accepts_y_none():
    """y may be None; forward still returns correct logits."""
    np.random.seed(3)
    m = LogisticRegression(3, 2)
    X = np.random.default_rng(4).standard_normal((6, 3))
    logits_none = m.forward(X, None)
    logits_no_arg = m.forward(X)
    assert np.array_equal(logits_none, logits_no_arg)


def test_forward_empty_batch():
    """forward with 0 samples returns shape (0, n_classes)."""
    m = LogisticRegression(5, 3)
    X = np.empty((0, 5), dtype=np.float64)
    logits = m.forward(X)
    assert logits.shape == (0, 3)


# ---------------------------------------------------------------------------
# predict
# ---------------------------------------------------------------------------


def test_predict_shape_and_range():
    """predict returns 1-D array with labels in [0, n_classes)."""
    np.random.seed(10)
    m = LogisticRegression(6, 4)
    X = np.random.default_rng(11).standard_normal((30, 6))
    preds = m.predict(X)
    assert preds.ndim == 1
    assert preds.shape == (30,)
    assert np.all(preds >= 0) and np.all(preds < 4)


def test_predict_matches_argmax_of_logits():
    """predict agrees with np.argmax(forward(X), axis=1)."""
    np.random.seed(12)
    m = LogisticRegression(4, 3)
    X = np.random.default_rng(13).standard_normal((15, 4))
    preds = m.predict(X)
    logits = m.forward(X)
    expected = np.argmax(logits, axis=1)
    assert np.array_equal(preds, expected)


def test_predict_empty_batch():
    """predict with 0 samples returns empty array."""
    m = LogisticRegression(5, 3)
    X = np.empty((0, 5), dtype=np.float64)
    preds = m.predict(X)
    assert preds.shape == (0,)


def test_predict_positive_on_separable_data():
    """On well-separated synthetic data, model achieves high accuracy."""
    np.random.seed(20)
    rng = np.random.default_rng(21)
    n_features, n_classes = 5, 2
    n = 200
    # Generate two clusters far apart along axis 0
    class0 = rng.standard_normal((n // 2, n_features)) - 5.0
    class1 = rng.standard_normal((n // 2, n_features)) + 5.0
    X = np.vstack([class0, class1])
    y = np.array([0] * (n // 2) + [1] * (n // 2))
    # Train with many gradient steps
    m = LogisticRegression(n_features, n_classes)
    lr = 0.1
    for _ in range(500):
        grad = m.gradient(X, y)
        m.W -= lr * grad['W']
        m.b -= lr * grad['b']
    acc = m.accuracy(X, y)
    assert acc > 0.90, f"Expected high accuracy on separable data, got {acc}"


# ---------------------------------------------------------------------------
# loss
# ---------------------------------------------------------------------------


def test_loss_is_non_negative():
    """loss returns a non-negative float."""
    np.random.seed(30)
    m = LogisticRegression(4, 3)
    X = np.random.default_rng(31).standard_normal((20, 4))
    y = np.random.default_rng(32).integers(0, 3, size=(20,))
    val = m.loss(X, y)
    assert isinstance(val, float)
    assert val >= 0


def test_loss_equals_log_n_classes_at_zero_init():
    """With zero weights and zero bias, loss == log(n_classes)."""
    nf, nc = 4, 5
    m = LogisticRegression(nf, nc)
    m.W[:] = 0.0
    m.b[:] = 0.0
    X = np.ones((10, nf))
    y = np.zeros(10, dtype=int)
    val = m.loss(X, y)
    expected = float(np.log(nc))
    assert abs(val - expected) < 1e-6, f"Expected {expected}, got {val}"


def test_loss_empty_batch_returns_inf():
    """loss returns float('inf') when batch is empty."""
    m = LogisticRegression(4, 3)
    X = np.empty((0, 4), dtype=np.float64)
    y = np.empty((0,), dtype=int)
    val = m.loss(X, y)
    assert val == float('inf')


def test_loss_decreases_with_training():
    """Loss decreases after training on a learnable dataset."""
    rng = np.random.default_rng(40)
    nf, nc = 3, 3
    n = 150
    # Simple dataset: each class centred at a distinct vertex
    centers = np.eye(nc) * 3.0
    X_parts, y_parts = [], []
    for c in range(nc):
        X_parts.append(rng.standard_normal((n // nc, nf)) + centers[c])
        y_parts.append(np.full(n // nc, c))
    X = np.vstack(X_parts)
    y = np.concatenate(y_parts)

    m = LogisticRegression(nf, nc)
    initial_loss = m.loss(X, y)

    lr = 0.05
    for _ in range(300):
        grad = m.gradient(X, y)
        m.W -= lr * grad['W']
        m.b -= lr * grad['b']

    final_loss = m.loss(X, y)
    assert final_loss < initial_loss, (
        f"Loss did not decrease: initial={initial_loss}, final={final_loss}"
    )


# ---------------------------------------------------------------------------
# gradient
# ---------------------------------------------------------------------------


def test_gradient_keys_and_shapes():
    """gradient returns dict with 'W' and 'b' of correct shapes."""
    nf, nc, n = 5, 3, 10
    m = LogisticRegression(nf, nc)
    X = np.random.default_rng(50).standard_normal((n, nf))
    y = np.random.default_rng(51).integers(0, nc, size=(n,))
    grad = m.gradient(X, y)
    assert set(grad.keys()) == {'W', 'b'}
    assert grad['W'].shape == (nc, nf)
    assert grad['b'].shape == (nc,)


def test_gradient_numerical_check():
    """Analytical gradient matches numerical (finite-difference) gradient."""
    np.random.seed(60)
    nf, nc, n = 4, 3, 8
    m = LogisticRegression(nf, nc)
    X = np.random.default_rng(61).standard_normal((n, nf))
    y = np.random.default_rng(62).integers(0, nc, size=(n,))

    grad = m.gradient(X, y)
    eps_fd = 1e-6
    # Check W gradient at a few entries
    for i, j in [(0, 0), (1, 2), (2, 3)]:
        orig = m.W[i, j]
        m.W[i, j] = orig + eps_fd
        loss_plus = m.loss(X, y)
        m.W[i, j] = orig - eps_fd
        loss_minus = m.loss(X, y)
        m.W[i, j] = orig
        numerical = (loss_plus - loss_minus) / (2 * eps_fd)
        assert abs(grad['W'][i, j] - numerical) < 1e-5, (
            f"W[{i},{j}] mismatch: analytical={grad['W'][i, j]}, "
            f"numerical={numerical}"
        )
    # Check b gradient at a few entries
    for k in [0, 1, 2]:
        orig = m.b[k]
        m.b[k] = orig + eps_fd
        loss_plus = m.loss(X, y)
        m.b[k] = orig - eps_fd
        loss_minus = m.loss(X, y)
        m.b[k] = orig
        numerical = (loss_plus - loss_minus) / (2 * eps_fd)
        assert abs(grad['b'][k] - numerical) < 1e-5, (
            f"b[{k}] mismatch: analytical={grad['b'][k]}, numerical={numerical}"
        )


def test_gradient_empty_batch_returns_zeros():
    """gradient with 0 samples returns dicts of zeros."""
    nf, nc = 4, 3
    m = LogisticRegression(nf, nc)
    X = np.empty((0, nf), dtype=np.float64)
    y = np.empty((0,), dtype=int)
    grad = m.gradient(X, y)
    assert np.allclose(grad['W'], 0.0)
    assert np.allclose(grad['b'], 0.0)


# ---------------------------------------------------------------------------
# accuracy
# ---------------------------------------------------------------------------


def test_accuracy_in_unit_interval():
    """accuracy returns a value in [0, 1]."""
    np.random.seed(70)
    m = LogisticRegression(4, 3)
    X = np.random.default_rng(71).standard_normal((20, 4))
    y = np.random.default_rng(72).integers(0, 3, size=(20,))
    acc = m.accuracy(X, y)
    assert 0.0 <= acc <= 1.0


def test_accuracy_perfect_when_model_matches():
    """If W, b are set so predictions are exact, accuracy == 1.0."""
    nf, nc, n = 3, 2, 10
    m = LogisticRegression(nf, nc)
    # Set weights so class 0 is always predicted when feature 0 > 0
    m.W = np.array([[1.0, 0.0, 0.0], [-1.0, 0.0, 0.0]])
    m.b = np.array([0.0, 0.0])
    X = np.column_stack([np.linspace(1, 10, n), np.zeros(n), np.zeros(n)])
    y = np.zeros(n, dtype=int)  # all class 0
    acc = m.accuracy(X, y)
    assert acc == 1.0


def test_accuracy_empty_batch_returns_zero():
    """accuracy returns 0.0 for empty batch."""
    m = LogisticRegression(4, 3)
    X = np.empty((0, 4), dtype=np.float64)
    y = np.empty((0,), dtype=int)
    acc = m.accuracy(X, y)
    assert acc == 0.0
