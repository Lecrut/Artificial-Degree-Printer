import numpy as np
import pytest
from local_trainer import train_local, EPS
from academic_blueprint import N_FEATURES, N_CLASSES


def test_returns_tuple_of_weights_and_float():
    """Verify train_local returns a tuple (ndarray, float) with correct shapes and types."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((100, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=100)
    weights = np.zeros((N_FEATURES, N_CLASSES))
    mu, lr, local_epochs, batch_size, seed = 0.01, 0.01, 2, 32, 123

    result = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert isinstance(result, tuple)
    assert len(result) == 2
    new_weights, loss = result
    assert isinstance(new_weights, np.ndarray)
    assert new_weights.dtype == np.float64
    assert new_weights.shape == (N_FEATURES, N_CLASSES)
    assert isinstance(loss, float)
    assert loss >= 0


def test_empty_input_returns_copy_and_inf():
    """When len(X) == 0, function returns (weights.copy(), float('inf'))."""
    weights = np.ones((N_FEATURES, N_CLASSES))
    X = np.empty((0, N_FEATURES))
    y = np.empty(0, dtype=np.int64)
    mu, lr, local_epochs, batch_size, seed = 0.01, 0.01, 2, 32, 0

    result = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert len(result) == 2
    new_weights, loss = result
    assert np.array_equal(new_weights, weights)
    assert new_weights is not weights
    assert loss == float('inf')


def test_weights_not_modified_in_place():
    """The weights argument is not mutated during training."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((50, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=50)
    weights = rng.standard_normal((N_FEATURES, N_CLASSES))
    weights_copy = weights.copy()

    mu, lr, local_epochs, batch_size, seed = 0.1, 0.05, 3, 16, 456
    train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert np.allclose(weights, weights_copy)


def test_determinism_with_same_seed():
    """Two calls with identical arguments return identical results."""
    rng = np.random.default_rng(100)
    X = rng.standard_normal((80, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=80)
    weights = np.zeros((N_FEATURES, N_CLASSES))
    mu, lr, local_epochs, batch_size, seed = 0.02, 0.01, 2, 20, 789

    nw1, l1 = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)
    nw2, l2 = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert np.array_equal(nw1, nw2)
    assert l1 == l2


def test_different_seed_different_results():
    """Different seeds produce different batch orderings and results."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((100, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=100)
    weights = rng.standard_normal((N_FEATURES, N_CLASSES)) * 0.01
    mu, lr, local_epochs, batch_size = 0.01, 0.01, 2, 25

    nw1, l1 = train_local(X, y, weights, mu, lr, local_epochs, batch_size, 11)
    nw2, l2 = train_local(X, y, weights, mu, lr, local_epochs, batch_size, 22)

    assert not np.allclose(nw1, nw2)


def test_mu_zero_reduces_to_standard_sgd():
    """When mu == 0, training uses no proximal term (FedAvg behaviour).
    Training on separable data should decrease loss below the initial level."""
    rng = np.random.default_rng(55)
    n_samples = 120
    X = rng.standard_normal((n_samples, N_FEATURES))
    true_w = rng.standard_normal((N_FEATURES, N_CLASSES))
    logits = X @ true_w
    y = np.argmax(logits, axis=1).astype(np.int64)

    weights_init = np.zeros((N_FEATURES, N_CLASSES))
    mu, lr, local_epochs, batch_size, seed = 0.0, 0.05, 5, 30, 999

    def compute_loss(X_, y_, w_):
        shifted = X_ @ w_ - np.max(X_ @ w_, axis=1, keepdims=True)
        exp_shifted = np.exp(shifted)
        softmax = exp_shifted / np.sum(exp_shifted, axis=1, keepdims=True)
        log_probs = np.log(softmax[np.arange(len(y_)), y_] + EPS)
        return float(-np.mean(log_probs))

    _, loss = train_local(X, y, weights_init, mu, lr, local_epochs, batch_size, seed)
    initial_loss = compute_loss(X, y, weights_init)
    assert loss < initial_loss + EPS


def test_mu_positive_pulls_weights_toward_global():
    """With large mu, the proximal term dominates and weights stay closer
    to the global weights compared to mu == 0."""
    rng = np.random.default_rng(77)
    X = rng.standard_normal((80, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=80)
    weights = rng.standard_normal((N_FEATURES, N_CLASSES))
    lr, local_epochs, batch_size, seed = 0.01, 3, 16, 321

    nw_small, _ = train_local(X, y, weights, 0.0, lr, local_epochs, batch_size, seed)
    nw_large, _ = train_local(X, y, weights, 10.0, lr, local_epochs, batch_size, seed)

    dist_small = float(np.linalg.norm(nw_small - weights))
    dist_large = float(np.linalg.norm(nw_large - weights))
    assert dist_large <= dist_small + EPS


def test_training_reduces_loss_on_separable_data():
    """Multi-epoch training on separable data should reduce loss compared to initial weights."""
    rng = np.random.default_rng(200)
    n_samples = 150
    X = rng.standard_normal((n_samples, N_FEATURES))
    true_w = rng.standard_normal((N_FEATURES, N_CLASSES))
    logits = X @ true_w
    y = np.argmax(logits, axis=1).astype(np.int64)

    weights_init = np.zeros((N_FEATURES, N_CLASSES))
    mu, lr, local_epochs, batch_size, seed = 0.0, 0.1, 10, 30, 42

    def compute_loss(X_, y_, w_):
        shifted = X_ @ w_ - np.max(X_ @ w_, axis=1, keepdims=True)
        exp_shifted = np.exp(shifted)
        softmax = exp_shifted / np.sum(exp_shifted, axis=1, keepdims=True)
        log_probs = np.log(softmax[np.arange(len(y_)), y_] + EPS)
        return float(-np.mean(log_probs))

    _, trained_loss = train_local(X, y, weights_init, mu, lr, local_epochs, batch_size, seed)
    initial_loss = compute_loss(X, y, weights_init)
    assert trained_loss < initial_loss - EPS


def test_batch_size_larger_than_dataset():
    """When batch_size > len(X), the full dataset forms a single batch."""
    rng = np.random.default_rng(88)
    X = rng.standard_normal((10, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=10)
    weights = np.zeros((N_FEATURES, N_CLASSES))
    mu, lr, local_epochs, batch_size, seed = 0.0, 0.01, 2, 100, 0

    new_weights, loss = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert new_weights.shape == (N_FEATURES, N_CLASSES)
    assert np.all(np.isfinite(new_weights))
    assert loss >= 0


def test_nonzero_initial_weights():
    """Training works correctly with non-zero initial global weights."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((60, N_FEATURES))
    y = rng.integers(0, N_CLASSES, size=60)
    weights = rng.standard_normal((N_FEATURES, N_CLASSES)) * 0.5
    weights_copy = weights.copy()
    mu, lr, local_epochs, batch_size, seed = 0.05, 0.02, 3, 16, 111

    new_weights, loss = train_local(X, y, weights, mu, lr, local_epochs, batch_size, seed)

    assert new_weights.shape == (N_FEATURES, N_CLASSES)
    assert np.all(np.isfinite(new_weights))
    assert loss >= 0
    assert np.allclose(weights, weights_copy)
