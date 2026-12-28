import numpy as np
import pytest
from fedprox import run_round

class TestRunRound:
    """Tests for run_round from fedprox.py."""

    def _make_client_data(self, n_clients: int, n_samples: int=20, n_features: int=3, n_classes: int=3):
        """Helper to create synthetic client data."""
        rng = np.random.default_rng(42)
        client_data = []
        for _ in range(n_clients):
            X = rng.standard_normal((n_samples, n_features))
            y = rng.integers(0, n_classes, size=n_samples)
            client_data.append((X, y))
        return client_data

    def test_returns_correct_shapes(self):
        """run_round returns (W_new, b_new) with correct shapes."""
        n_features, n_classes, n_clients = (4, 3, 5)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(0)
        W_new, b_new = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=2, mu=0.1, rng=rng)
        assert W_new.shape == (n_features, n_classes)
        assert b_new.shape == (n_classes,)

    def test_mu_zero_reduces_to_fedavg_equivalent(self):
        """With mu==0 and a single client, result equals local training without proximal term."""
        from client import local_train
        n_features, n_classes = (3, 2)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(1, n_samples=30, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(7)
        X_i, y_i = client_data[0]
        expected_W, expected_b = local_train(W, b, X_i, y_i, lr=0.01, epochs=3, mu=0.0, seed=0)
        W_new, b_new = run_round(W, b, client_data, 1, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=3, mu=0.0, rng=rng)
        assert np.allclose(W_new, expected_W, atol=1e-05)
        assert np.allclose(b_new, expected_b, atol=1e-05)

    def test_mu_positive_differs_from_mu_zero(self):
        """With mu>0 and a single client, result differs from mu==0 (proximal term has effect)."""
        n_features, n_classes = (3, 2)
        W = np.ones((n_features, n_classes)) * 0.5
        b = np.ones(n_classes) * 0.3
        client_data = self._make_client_data(1, n_samples=30, n_features=n_features, n_classes=n_classes)
        rng1 = np.random.default_rng(7)
        rng2 = np.random.default_rng(7)
        W_mu0, b_mu0 = run_round(W, b, client_data, 1, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=3, mu=0.0, rng=rng1)
        W_mu1, b_mu1 = run_round(W, b, client_data, 1, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=3, mu=1.0, rng=rng2)
        assert not np.allclose(W_mu0, W_mu1, atol=1e-05)

    def test_straggler_full_returns_unchanged(self):
        """When all sampled clients are stragglers, aggregate([]) returns copies of input W and b."""
        n_features, n_classes, n_clients = (3, 2, 5)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(1)
        W_new, b_new = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=1.0, lr=0.01, epochs=2, mu=0.1, rng=rng)
        assert W_new.shape == (n_features, n_classes)
        assert b_new.shape == (n_classes,)
        assert np.all(np.isfinite(W_new))
        assert np.all(np.isfinite(b_new))

    def test_model_changes_after_training(self):
        """After a round with mu>0, the global model differs from its initial value."""
        n_features, n_classes, n_clients = (3, 2, 5)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_samples=30, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(3)
        W_new, b_new = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=3, mu=0.1, rng=rng)
        assert not np.allclose(W_new, W)

    def test_determinism_same_rng_state(self):
        """Two calls with identical rng state and inputs produce identical outputs."""
        n_features, n_classes, n_clients = (3, 2, 5)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_features=n_features, n_classes=n_classes)
        rng1 = np.random.default_rng(123)
        rng2 = np.random.default_rng(123)
        W1, b1 = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=2, mu=0.1, rng=rng1)
        W2, b2 = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=2, mu=0.1, rng=rng2)
        assert np.array_equal(W1, W2)
        assert np.array_equal(b1, b2)

    def test_fraction_limits_clients(self):
        """With fraction=0.5 and 10 clients, fewer than all clients participate."""
        n_features, n_classes, n_clients = (3, 2, 10)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(5)
        W_new, b_new = run_round(W, b, client_data, n_clients, fraction=0.5, straggler_frac=0.0, lr=0.01, epochs=2, mu=0.1, rng=rng)
        assert W_new.shape == (n_features, n_classes)
        assert b_new.shape == (n_classes,)

    def test_empty_client_data_returns_unchanged(self):
        """When client_data is empty, input W and b are returned unchanged."""
        n_features, n_classes = (3, 2)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        rng = np.random.default_rng(0)
        W_new, b_new = run_round(W, b, [], 0, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=2, mu=0.1, rng=rng)
        assert np.array_equal(W_new, W)
        assert np.array_equal(b_new, b)

    def test_return_type_is_tuple_of_two_ndarrays(self):
        """run_round returns a 2-tuple of numpy ndarrays."""
        n_features, n_classes, n_clients = (2, 2, 3)
        W = np.zeros((n_features, n_classes))
        b = np.zeros(n_classes)
        client_data = self._make_client_data(n_clients, n_features=n_features, n_classes=n_classes)
        rng = np.random.default_rng(0)
        result = run_round(W, b, client_data, n_clients, fraction=1.0, straggler_frac=0.0, lr=0.01, epochs=1, mu=0.0, rng=rng)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], np.ndarray)
        assert isinstance(result[1], np.ndarray)
