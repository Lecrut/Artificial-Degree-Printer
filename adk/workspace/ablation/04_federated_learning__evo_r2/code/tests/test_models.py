import numpy as np
import pytest
from academic_blueprint.models import EPSILON, DEFAULT_SEED, train_local_fedavg, train_local_fedprox, predict_accuracy, compute_loss
from academic_blueprint.parameters import N_FEATURES, N_CLASSES, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE


def _make_simple_data(n_samples=100, n_features=4, n_classes=3, seed=42):
    """Create a simple linearly-separable-like dataset for testing."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n_samples, n_features))
    true_w = rng.standard_normal((n_features, n_classes))
    logits = X @ true_w + 0.5 * rng.standard_normal((n_samples, n_classes))
    y = np.argmax(logits, axis=1).astype(int)
    return (X, y)


def _make_weights(n_features=4, n_classes=3, seed=0):
    """Create a weight vector with correct shape."""
    rng = np.random.default_rng(seed)
    return rng.standard_normal(n_features * n_classes + n_classes)


class TestConstants:
    """Tests that module-level constants have correct types and values."""

    def test_epsilon_is_positive_float(self):
        assert isinstance(EPSILON, float)
        assert EPSILON > 0.0

    def test_default_seed_is_int(self):
        assert isinstance(DEFAULT_SEED, int)


class TestTrainLocalFedavg:
    """Tests for train_local_fedavg."""

    def test_returns_correct_shape(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        result = train_local_fedavg(X, y, w0)
        assert isinstance(result, np.ndarray)
        assert result.shape == w0.shape

    def test_deterministic_with_same_seed(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        r1 = train_local_fedavg(X, y, w0, seed=123)
        r2 = train_local_fedavg(X, y, w0, seed=123)
        assert np.array_equal(r1, r2)

    def test_different_seeds_give_different_results(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        r1 = train_local_fedavg(X, y, w0, seed=1)
        r2 = train_local_fedavg(X, y, w0, seed=2)
        assert not np.array_equal(r1, r2)

    def test_training_reduces_loss(self):
        X, y = _make_simple_data(n_samples=200, seed=7)
        w0 = _make_weights()
        loss_before = compute_loss(w0, X, y)
        w_trained = train_local_fedavg(X, y, w0, n_epochs=30, lr=0.05, seed=42)
        loss_after = compute_loss(w_trained, X, y)
        assert loss_after < loss_before

    def test_training_improves_accuracy(self):
        X, y = _make_simple_data(n_samples=300, seed=3)
        w0 = _make_weights()
        acc_before = predict_accuracy(w0, X, y)
        w_trained = train_local_fedavg(X, y, w0, n_epochs=50, lr=0.05, seed=42)
        acc_after = predict_accuracy(w_trained, X, y)
        assert acc_after > acc_before

    def test_empty_X_returns_global_weights(self):
        w0 = _make_weights()
        X_empty = np.empty((0, N_FEATURES))
        y_empty = np.empty((0,), dtype=int)
        result = train_local_fedavg(X_empty, y_empty, w0)
        assert np.array_equal(result, w0)

    def test_uses_custom_hyperparams(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        r = train_local_fedavg(X, y, w0, n_epochs=2, lr=0.1, batch_size=16, seed=55)
        assert r.shape == w0.shape
        r2 = train_local_fedavg(X, y, w0, n_epochs=10, lr=0.1, batch_size=16, seed=55)
        assert not np.array_equal(r, r2)


class TestTrainLocalFedprox:
    """Tests for train_local_fedprox."""

    def test_returns_correct_shape(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        result = train_local_fedprox(X, y, w0, mu=0.1)
        assert isinstance(result, np.ndarray)
        assert result.shape == w0.shape

    def test_deterministic_with_same_seed(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        r1 = train_local_fedprox(X, y, w0, mu=0.1, seed=99)
        r2 = train_local_fedprox(X, y, w0, mu=0.1, seed=99)
        assert np.array_equal(r1, r2)

    def test_mu_zero_equals_fedavg(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        w_avg = train_local_fedavg(X, y, w0, seed=42)
        w_prox = train_local_fedprox(X, y, w0, mu=0.0, seed=42)
        assert np.allclose(w_avg, w_prox, atol=1e-10)

    def test_proximal_term_pulls_toward_global(self):
        """With a large mu, the updated weights should be closer to global_weights
        than with a small mu (both trained from the same global_weights)."""
        X, y = _make_simple_data(n_samples=80, seed=10)
        w0 = _make_weights()
        w_small_mu = train_local_fedprox(X, y, w0, mu=0.001, seed=42, n_epochs=5, lr=0.05)
        w_large_mu = train_local_fedprox(X, y, w0, mu=1.0, seed=42, n_epochs=5, lr=0.05)
        dist_small = np.linalg.norm(w_small_mu - w0)
        dist_large = np.linalg.norm(w_large_mu - w0)
        assert dist_large < dist_small

    def test_training_reduces_local_loss(self):
        X, y = _make_simple_data(n_samples=200, seed=7)
        w0 = _make_weights()
        loss_before = compute_loss(w0, X, y)
        w_trained = train_local_fedprox(X, y, w0, mu=0.01, n_epochs=30, lr=0.05, seed=42)
        loss_after = compute_loss(w_trained, X, y)
        assert loss_after < loss_before

    def test_empty_X_returns_global_weights(self):
        w0 = _make_weights()
        X_empty = np.empty((0, N_FEATURES))
        y_empty = np.empty((0,), dtype=int)
        result = train_local_fedprox(X_empty, y_empty, w0, mu=0.5)
        assert np.array_equal(result, w0)

    def test_different_mu_gives_different_results(self):
        X, y = _make_simple_data()
        w0 = _make_weights()
        r1 = train_local_fedprox(X, y, w0, mu=0.01, seed=42)
        r2 = train_local_fedprox(X, y, w0, mu=1.0, seed=42)
        assert not np.allclose(r1, r2)


class TestPredictAccuracy:
    """Tests for predict_accuracy."""

    def test_returns_float_in_unit_interval(self):
        X, y = _make_simple_data()
        w = _make_weights()
        acc = predict_accuracy(w, X, y)
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0

    def test_perfect_weights_give_high_accuracy(self):
        """Construct weights that encode a known linear boundary and verify accuracy."""
        rng = np.random.default_rng(77)
        n_features, n_classes, n_samples = (3, 2, 60)
        W_true = np.zeros((n_features, n_classes))
        W_true[0, 0] = 2.0
        W_true[1, 1] = 2.0
        b_true = np.zeros(n_classes)
        X = rng.standard_normal((n_samples, n_features))
        logits = X @ W_true + b_true
        y = np.argmax(logits, axis=1).astype(int)
        w_perfect = np.concatenate([W_true.flatten(), b_true])
        acc = predict_accuracy(w_perfect, X, y)
        assert acc == 1.0

    def test_trained_vs_random_weights_on_separable_data(self):
        """Trained weights should classify better than random weights on highly separable data."""
        rng = np.random.default_rng(77)
        n_features, n_classes, n_samples = (3, 2, 60)
        W_true = np.zeros((n_features, n_classes))
        W_true[0, 0] = 2.0
        W_true[1, 1] = 2.0
        b_true = np.zeros(n_classes)
        X = rng.standard_normal((n_samples, n_features))
        logits = X @ W_true + b_true
        y = np.argmax(logits, axis=1).astype(int)
        # Start from zero weights, train to recover true model
        w_zero = np.zeros(n_features * n_classes + n_classes)
        w_trained = train_local_fedavg(X, y, w_zero, n_epochs=100, lr=0.1, seed=42)
        acc_zero = predict_accuracy(w_zero, X, y)
        acc_trained = predict_accuracy(w_trained, X, y)
        assert acc_trained > acc_zero

    def test_empty_X_returns_zero(self):
        w = _make_weights()
        X_empty = np.empty((0, N_FEATURES))
        y_empty = np.empty((0,), dtype=int)
        assert predict_accuracy(w, X_empty, y_empty) == 0.0

    def test_all_same_class_labels(self):
        """When all labels are the same class, accuracy reflects that single class prediction."""
        rng = np.random.default_rng(50)
        X = rng.standard_normal((50, N_FEATURES))
        y = np.full(50, 1, dtype=int)
        w = np.zeros(N_FEATURES * N_CLASSES + N_CLASSES)
        w[N_FEATURES * N_CLASSES + 1] = 100.0
        acc = predict_accuracy(w, X, y)
        assert acc == 1.0


class TestComputeLoss:
    """Tests for compute_loss."""

    def test_returns_non_negative_float(self):
        X, y = _make_simple_data()
        w = _make_weights()
        loss = compute_loss(w, X, y)
        assert isinstance(loss, float)
        assert loss >= 0.0

    def test_uniform_prediction_equals_log_n_classes(self):
        """When logits are all zero (uniform softmax), loss = log(n_classes)."""
        n_classes_local = 3
        rng = np.random.default_rng(123)
        X = rng.standard_normal((50, 4))
        y = rng.integers(0, n_classes_local, size=50).astype(int)
        # Zero weights AND zero features yield logits = X @ 0 + 0 = 0
        w_zero = np.zeros(4 * n_classes_local + n_classes_local)
        # To truly get zero logits, use zero weights with zero-mean features
        X_zeros = np.zeros((50, 4))
        loss = compute_loss(w_zero, X_zeros, y)
        expected = np.log(n_classes_local)
        assert abs(loss - expected) < 1e-6

    def test_perfect_weights_give_low_loss(self):
        """Strong weights that perfectly predict labels should yield very small loss."""
        rng = np.random.default_rng(77)
        n_features, n_classes, n_samples = (3, 2, 60)
        W_true = np.zeros((n_features, n_classes))
        W_true[0, 0] = 2.0
        W_true[1, 1] = 2.0
        b_true = np.zeros(n_classes)
        X = rng.standard_normal((n_samples, n_features))
        logits = X @ W_true + b_true
        y = np.argmax(logits, axis=1).astype(int)
        w_perfect = np.concatenate([W_true.flatten() * 5, b_true])
        loss = compute_loss(w_perfect, X, y)
        assert loss < 0.1

    def test_higher_confidence_wrong_prediction_increases_loss(self):
        """Making wrong predictions with more confidence should increase loss."""
        n_features, n_classes = (2, 3)
        X = np.array([[1.0, 0.0], [0.0, 1.0]])
        y = np.array([0, 1], dtype=int)
        w_wrong = np.array([0.0, 0.0, 10.0, 10.0, 0.0, 0.0, 0.0, 10.0, 10.0, 0.0])
        w_correct = np.array([5.0, -5.0, 0.0, 0.0, 5.0, -5.0, 0.0, -5.0, 5.0, 0.0])
        loss_wrong = compute_loss(w_wrong, X, y)
        loss_correct = compute_loss(w_correct, X, y)
        assert loss_wrong > loss_correct

    def test_empty_X_returns_zero(self):
        w = _make_weights()
        X_empty = np.empty((0, N_FEATURES))
        y_empty = np.empty((0,), dtype=int)
        assert compute_loss(w, X_empty, y_empty) == 0.0

    def test_training_reduces_loss(self):
        """After training, the loss on training data should decrease."""
        X, y = _make_simple_data(n_samples=200, seed=15)
        w0 = _make_weights()
        loss_before = compute_loss(w0, X, y)
        w_trained = train_local_fedavg(X, y, w0, n_epochs=30, lr=0.05, seed=42)
        loss_after = compute_loss(w_trained, X, y)
        assert loss_after < loss_before

    def test_loss_is_consistent_with_accuracy(self):
        """A model with higher accuracy should generally have lower loss (on same data)."""
        n_features_local, n_classes_local = (4, 3)
        X, y = _make_simple_data(n_samples=200, seed=20, n_features=n_features_local, n_classes=n_classes_local)
        w_weak = np.zeros(n_features_local * n_classes_local + n_classes_local)
        w_strong = train_local_fedavg(X, y, _make_weights(), n_epochs=50, lr=0.05, seed=42)
        acc_weak = predict_accuracy(w_weak, X, y)
        acc_strong = predict_accuracy(w_strong, X, y)
        loss_weak = compute_loss(w_weak, X, y)
        loss_strong = compute_loss(w_strong, X, y)
        assert acc_strong > acc_weak
        assert loss_strong < loss_weak
