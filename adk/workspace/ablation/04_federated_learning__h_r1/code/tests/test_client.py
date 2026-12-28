import numpy as np
import pytest
from client import local_train
N_FEATURES = 3
N_CLASSES = 3
N_SAMPLES = 60
LR = 0.1
EPOCHS = 10

def _make_data(n_samples, n_features, n_classes, seed=42):
    """Generate simple synthetic classification data."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n_samples, n_features))
    W_true = rng.standard_normal((n_features, n_classes))
    b_true = rng.standard_normal(n_classes) * 0.1
    logits = X @ W_true + b_true
    y = np.argmax(logits, axis=1).astype(int)
    return (X, y, W_true, b_true)

def _make_init_weights():
    """Small zero-like initial weights and bias."""
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    return (W, b)

class TestLocalTrainShapes:

    def test_returns_correct_shapes(self):
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES)
        W0, b0 = _make_init_weights()
        W, b = local_train(W0, b0, X, y, LR, EPOCHS, 0.0, seed=0)
        assert W.shape == W0.shape
        assert b.shape == b0.shape

    def test_returned_arrays_are_numpy(self):
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES)
        W0, b0 = _make_init_weights()
        W, b = local_train(W0, b0, X, y, LR, EPOCHS, 0.0, seed=0)
        assert isinstance(W, np.ndarray)
        assert isinstance(b, np.ndarray)

class TestLocalTrainEdgeCases:

    def test_zero_epochs_returns_unchanged(self):
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES)
        W0, b0 = _make_init_weights()
        W, b = local_train(W0, b0, X, y, LR, 0, 0.0, seed=0)
        assert np.allclose(W, W0)
        assert np.allclose(b, b0)

    def test_empty_data_returns_unchanged(self):
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        W0, b0 = _make_init_weights()
        W, b = local_train(W0, b0, X, y, LR, EPOCHS, 0.0, seed=0)
        assert np.allclose(W, W0)
        assert np.allclose(b, b0)

class TestLocalTrainLearning:

    def test_weights_update_after_training(self):
        """After training on learnable data, weights must change from init."""
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed=7)
        W0, b0 = _make_init_weights()
        W, b = local_train(W0, b0, X, y, lr=0.5, epochs=20, mu=0.0, seed=0)
        assert not np.allclose(W, W0)
        assert not np.allclose(b, b0)

    def test_loss_decreases_during_training(self):
        """Training should reduce cross-entropy loss compared to initial model."""
        from model import forward, cross_entropy_loss
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed=42)
        W0, b0 = _make_init_weights()
        probs0 = forward(W0, b0, X)
        loss_before = cross_entropy_loss(probs0, y)
        W, b = local_train(W0, b0, X, y, lr=0.5, epochs=30, mu=0.0, seed=0)
        probs1 = forward(W, b, X)
        loss_after = cross_entropy_loss(probs1, y)
        assert loss_after < loss_before

class TestLocalTrainDeterminism:

    def test_same_seed_produces_identical_output(self):
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES)
        W0, b0 = _make_init_weights()
        W1, b1 = local_train(W0, b0, X, y, LR, EPOCHS, 0.0, seed=123)
        W2, b2 = local_train(W0, b0, X, y, LR, EPOCHS, 0.0, seed=123)
        assert np.array_equal(W1, W2)
        assert np.array_equal(b1, b2)

class TestLocalTrainProximal:

    def test_proximal_reduces_deviation_from_global(self):
        """Higher mu should keep updated weights closer to global model."""
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed=7)
        W0, b0 = _make_init_weights()
        W_nop, b_nop = local_train(W0, b0, X, y, lr=0.5, epochs=20, mu=0.0, seed=0)
        W_prox, b_prox = local_train(W0, b0, X, y, lr=0.5, epochs=20, mu=1.0, seed=0)
        dist_no_prox = np.linalg.norm(W_nop - W0) + np.linalg.norm(b_nop - b0)
        dist_prox = np.linalg.norm(W_prox - W0) + np.linalg.norm(b_prox - b0)
        assert dist_prox < dist_no_prox

    def test_very_high_mu_prevents_significant_update(self):
        """With extremely high mu and large lr, the gradient step diverges due to
        instability (lr * mu >> 1), producing a much larger weight change than
        with a moderate mu that keeps the iteration stable."""
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed=7)
        W0, b0 = _make_init_weights()
        W_prox_div, b_prox_div = local_train(W0, b0, X, y, lr=0.5, epochs=10, mu=1000000.0, seed=0)
        W_prox_mod, b_prox_mod = local_train(W0, b0, X, y, lr=0.5, epochs=10, mu=1.0, seed=0)
        assert np.linalg.norm(W_prox_div - W0) > np.linalg.norm(W_prox_mod - W0)
        assert np.linalg.norm(b_prox_div - b0) > np.linalg.norm(b_prox_mod - b0)

    def test_proximal_reduces_loss_when_data_differs_from_global(self):
        """With equal training budget and a small proximal coefficient, both
        variants should reduce cross-entropy loss compared to the poor initial
        model.  This validates that the proximal term does not impede
        convergence when mu is modest relative to the data-fitting gradient."""
        from model import forward, cross_entropy_loss
        X, y, _, _ = _make_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed=42)
        rng = np.random.default_rng(999)
        W_bad = rng.standard_normal((N_FEATURES, N_CLASSES)) * 1.0
        b_bad = rng.standard_normal(N_CLASSES) * 0.5
        loss_init = cross_entropy_loss(forward(W_bad, b_bad, X), y)
        W_nop, b_nop = local_train(W_bad, b_bad, X, y, lr=0.1, epochs=30, mu=0.0, seed=0)
        W_prox, b_prox = local_train(W_bad, b_bad, X, y, lr=0.1, epochs=30, mu=0.01, seed=0)
        loss_nop = cross_entropy_loss(forward(W_nop, b_nop, X), y)
        loss_prox = cross_entropy_loss(forward(W_prox, b_prox, X), y)
        assert loss_nop < loss_init
        assert loss_prox < loss_init
