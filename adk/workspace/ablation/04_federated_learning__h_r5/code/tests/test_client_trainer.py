"""Unit tests for client_trainer.py — local_train_fedavg, local_train_fedprox, compute_accuracy."""
import numpy as np
import pytest
from client_trainer import local_train_fedavg, local_train_fedprox, compute_accuracy
N_FEATURES = 4
N_CLASSES = 3
SEED = 42
LR = 0.1
N_EPOCHS = 5

class TestComputeAccuracy:
    """Tests for compute_accuracy."""

    def test_empty_returns_zero(self):
        weights = np.zeros((N_FEATURES, N_CLASSES))
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        assert compute_accuracy(weights, X, y) == 0.0

    def test_perfect_accuracy(self):
        """Weights that encode a clear decision boundary should yield accuracy 1.0."""
        weights = np.zeros((N_FEATURES, N_CLASSES))
        for i in range(N_CLASSES):
            weights[i, i] = 100.0
        X = np.eye(N_FEATURES)[:N_CLASSES]
        y = np.arange(N_CLASSES)
        acc = compute_accuracy(weights, X, y)
        assert acc == 1.0

    def test_accuracy_is_between_zero_and_one(self):
        rng = np.random.default_rng(0)
        weights = rng.standard_normal((N_FEATURES, N_CLASSES))
        X = rng.standard_normal((50, N_FEATURES))
        y = rng.integers(0, N_CLASSES, size=50)
        acc = compute_accuracy(weights, X, y)
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0

    def test_wrong_weights_give_low_accuracy(self):
        """Weights pointing to the wrong classes should yield accuracy below 0.5."""
        weights = np.zeros((N_FEATURES, N_CLASSES))
        for i in range(N_CLASSES):
            weights[(i + 1) % N_FEATURES, i] = 100.0
        X = np.eye(N_FEATURES)[:N_CLASSES]
        y = np.arange(N_CLASSES)
        acc = compute_accuracy(weights, X, y)
        assert acc < 0.5

    def test_returns_float_type(self):
        rng = np.random.default_rng(7)
        weights = rng.standard_normal((N_FEATURES, N_CLASSES))
        X = rng.standard_normal((10, N_FEATURES))
        y = rng.integers(0, N_CLASSES, size=10)
        result = compute_accuracy(weights, X, y)
        assert isinstance(result, float)

class TestLocalTrainFedavg:
    """Tests for local_train_fedavg."""

    def _make_data(self, n_samples=60, seed=0):
        rng = np.random.default_rng(seed)
        X = rng.standard_normal((n_samples, N_FEATURES))
        true_w = np.zeros((N_FEATURES, N_CLASSES))
        true_w[0, 0] = 1.0
        true_w[1, 1] = 1.0
        true_w[2, 2] = 1.0
        logits = X @ true_w
        y = np.argmax(logits, axis=1)
        return (X, y, true_w)

    def test_shape_preserved(self):
        X, y, _ = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        w_out, loss = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        assert w_out.shape == (N_FEATURES, N_CLASSES)

    def test_loss_is_nonnegative_float(self):
        X, y, _ = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        _, loss = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        assert isinstance(loss, float)
        assert loss >= 0.0

    def test_training_reduces_loss(self):
        """Training should reduce loss compared to the initial weights."""
        X, y, _ = self._make_data(n_samples=90, seed=1)
        weights = np.zeros((N_FEATURES, N_CLASSES))
        _, loss_after = local_train_fedavg(weights, X, y, 50, 0.5, SEED)
        _, loss_zero = local_train_fedavg(weights, X, y, 0, LR, SEED)
        if loss_zero > 0:
            assert loss_after < loss_zero

    def test_determinism_same_seed(self):
        X, y, _ = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        w1, l1 = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        w2, l2 = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        assert np.array_equal(w1, w2)
        assert l1 == l2

    def test_empty_dataset_returns_original(self):
        weights = np.ones((N_FEATURES, N_CLASSES))
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        w_out, loss = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        assert np.array_equal(w_out, weights)
        assert loss == 0.0

    def test_weights_changed_after_training(self):
        """After training on non-trivial data the weights should differ from init."""
        X, y, _ = self._make_data(n_samples=120, seed=2)
        weights = np.zeros((N_FEATURES, N_CLASSES))
        w_out, _ = local_train_fedavg(weights, X, y, 30, 0.5, SEED)
        assert not np.array_equal(w_out, weights)

class TestLocalTrainFedprox:
    """Tests for local_train_fedprox."""

    def _make_data(self, n_samples=60, seed=0):
        rng = np.random.default_rng(seed)
        X = rng.standard_normal((n_samples, N_FEATURES))
        true_w = np.zeros((N_FEATURES, N_CLASSES))
        true_w[0, 0] = 1.0
        true_w[1, 1] = 1.0
        true_w[2, 2] = 1.0
        logits = X @ true_w
        y = np.argmax(logits, axis=1)
        return (X, y, true_w)

    def test_shape_preserved(self):
        X, y, true_w = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        w_out, loss = local_train_fedprox(weights, true_w, X, y, N_EPOCHS, LR, 0.01, SEED)
        assert w_out.shape == (N_FEATURES, N_CLASSES)

    def test_loss_is_nonnegative_float(self):
        X, y, true_w = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        _, loss = local_train_fedprox(weights, true_w, X, y, N_EPOCHS, LR, 0.01, SEED)
        assert isinstance(loss, float)
        assert loss >= 0.0

    def test_mu_zero_matches_fedavg(self):
        """With mu=0, fedprox should be equivalent to fedavg."""
        X, y, true_w = self._make_data(n_samples=80, seed=3)
        weights = np.zeros((N_FEATURES, N_CLASSES))
        mu = 0.0
        w_avg, loss_avg = local_train_fedavg(weights, X, y, N_EPOCHS, LR, SEED)
        w_prox, loss_prox = local_train_fedprox(weights, true_w, X, y, N_EPOCHS, LR, mu, SEED)
        assert np.allclose(w_avg, w_prox, atol=1e-09)
        assert abs(loss_avg - loss_prox) < 1e-09

    def test_proximal_term_pulls_toward_global(self):
        """With large mu, trained weights should stay closer to global_weights."""
        X, y, true_w = self._make_data(n_samples=120, seed=4)
        start = np.zeros((N_FEATURES, N_CLASSES))
        w_high, _ = local_train_fedprox(start, true_w, X, y, 20, 0.5, 0.1, SEED)
        w_low, _ = local_train_fedprox(start, true_w, X, y, 20, 0.5, 0.001, SEED)
        dist_high = np.linalg.norm(w_high - true_w)
        dist_low = np.linalg.norm(w_low - true_w)
        assert not np.isnan(dist_high)
        assert dist_high < dist_low

    def test_determinism_same_seed(self):
        X, y, true_w = self._make_data()
        weights = np.zeros((N_FEATURES, N_CLASSES))
        w1, l1 = local_train_fedprox(weights, true_w, X, y, N_EPOCHS, LR, 0.1, SEED)
        w2, l2 = local_train_fedprox(weights, true_w, X, y, N_EPOCHS, LR, 0.1, SEED)
        assert np.array_equal(w1, w2)
        assert l1 == l2

    def test_empty_dataset_returns_original(self):
        weights = np.ones((N_FEATURES, N_CLASSES))
        global_w = np.zeros((N_FEATURES, N_CLASSES))
        X = np.empty((0, N_FEATURES))
        y = np.empty(0, dtype=int)
        w_out, loss = local_train_fedprox(weights, global_w, X, y, N_EPOCHS, LR, 0.1, SEED)
        assert np.array_equal(w_out, weights)
        assert loss == 0.0

    def test_training_reduces_loss(self):
        """After training, loss should be lower than at the start."""
        X, y, true_w = self._make_data(n_samples=90, seed=5)
        weights = np.zeros((N_FEATURES, N_CLASSES))
        _, loss_after = local_train_fedprox(weights, true_w, X, y, 50, 0.5, 0.01, SEED)
        _, loss_zero = local_train_fedprox(weights, true_w, X, y, 0, LR, 0.01, SEED)
        if loss_zero > 0:
            assert loss_after < loss_zero
