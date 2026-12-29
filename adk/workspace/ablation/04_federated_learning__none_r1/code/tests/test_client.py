"""Tests for the train_local function in client.py."""
import numpy as np
import pytest
from client import train_local

class TestTrainLocalReturnStructure:
    """Verify the return dict has exactly the declared keys and types."""

    def test_return_keys_exact(self):
        rng = np.random.default_rng(42)
        data = rng.standard_normal((50, 4))
        labels = rng.integers(0, 3, size=50)
        w_global = np.zeros((4, 3))
        result = train_local(data, labels, w_global, local_epochs=1, lr=0.01, mu=0.0, batch_size=16, seed=0)
        assert set(result.keys()) == {'weights', 'n_samples', 'loss'}

    def test_weights_shape(self):
        n, d, c = (60, 5, 3)
        rng = np.random.default_rng(7)
        data = rng.standard_normal((n, d))
        labels = rng.integers(0, c, size=n)
        w_global = rng.standard_normal((d, c))
        result = train_local(data, labels, w_global, local_epochs=1, lr=0.01, mu=0.1, batch_size=32, seed=0)
        assert isinstance(result['weights'], np.ndarray)
        assert result['weights'].shape == (d, c)

    def test_n_samples_type_and_value(self):
        n = 40
        rng = np.random.default_rng(1)
        data = rng.standard_normal((n, 3))
        labels = rng.integers(0, 3, size=n)
        w_global = np.zeros((3, 3))
        result = train_local(data, labels, w_global, local_epochs=1, lr=0.01, mu=0.0, batch_size=16, seed=0)
        assert isinstance(result['n_samples'], (int, np.integer))
        assert result['n_samples'] == n

    def test_loss_is_float(self):
        rng = np.random.default_rng(3)
        data = rng.standard_normal((30, 4))
        labels = rng.integers(0, 2, size=30)
        w_global = np.zeros((4, 2))
        result = train_local(data, labels, w_global, local_epochs=2, lr=0.01, mu=0.0, batch_size=10, seed=0)
        assert isinstance(result['loss'], (float, np.floating))

class TestTrainLocalEdgeCases:
    """Test empty-data and zero-sample edge cases."""

    def test_empty_data_returns_zeros(self):
        d, c = (4, 3)
        w_global = np.ones((d, c))
        data = np.empty((0, d))
        labels = np.empty((0,), dtype=np.int32)
        result = train_local(data, labels, w_global, local_epochs=3, lr=0.01, mu=0.1, batch_size=16, seed=0)
        assert np.array_equal(result['weights'], np.zeros((d, c)))
        assert result['n_samples'] == 0
        assert result['loss'] == 0.0

    def test_empty_data_w_global_not_modified(self):
        d, c = (5, 2)
        w_global = np.ones((d, c)) * 7.0
        original = w_global.copy()
        data = np.empty((0, d))
        labels = np.empty((0,), dtype=np.int32)
        train_local(data, labels, w_global, local_epochs=1, lr=0.01, mu=0.5, batch_size=16, seed=0)
        assert np.array_equal(w_global, original)

class TestTrainLocalNoMutation:
    """Verify that w_global is never modified by train_local."""

    def test_w_global_unchanged_after_training(self):
        rng = np.random.default_rng(10)
        data = rng.standard_normal((80, 4))
        labels = rng.integers(0, 3, size=80)
        w_global = rng.standard_normal((4, 3))
        original = w_global.copy()
        train_local(data, labels, w_global, local_epochs=5, lr=0.01, mu=0.1, batch_size=16, seed=0)
        assert np.array_equal(w_global, original)

class TestTrainLocalDeterminism:
    """Determinism: same seed -> same result; different seed -> different shuffles."""

    def test_same_seed_identical_results(self):
        rng = np.random.default_rng(20)
        data = rng.standard_normal((100, 5))
        labels = rng.integers(0, 3, size=100)
        w_global = rng.standard_normal((5, 3))
        r1 = train_local(data, labels, w_global, local_epochs=2, lr=0.01, mu=0.1, batch_size=16, seed=42)
        r2 = train_local(data, labels, w_global, local_epochs=2, lr=0.01, mu=0.1, batch_size=16, seed=42)
        assert np.allclose(r1['weights'], r2['weights'])
        assert r1['loss'] == r2['loss']

    def test_different_seeds_different_weights(self):
        """Different seeds produce different mini-batch shuffles
        and therefore different weight matrices."""
        rng = np.random.default_rng(21)
        data = rng.standard_normal((100, 5))
        labels = rng.integers(0, 3, size=100)
        w_global = rng.standard_normal((5, 3))
        r1 = train_local(data, labels, w_global, local_epochs=3, lr=0.01, mu=0.0, batch_size=16, seed=1)
        r2 = train_local(data, labels, w_global, local_epochs=3, lr=0.01, mu=0.0, batch_size=16, seed=2)
        assert not np.allclose(r1['weights'], r2['weights'])

class TestTrainLocalLearning:
    """Positive tests: training actually changes weights and reduces loss."""

    def test_weights_change_from_zero(self):
        """Training on learnable data moves weights away from zero."""
        n, d, c = (200, 4, 3)
        rng = np.random.default_rng(55)
        data = rng.standard_normal((n, d))
        labels = rng.integers(0, c, size=n)
        w_global = np.zeros((d, c))
        result = train_local(data, labels, w_global, local_epochs=10, lr=0.1, mu=0.0, batch_size=32, seed=0)
        assert np.any(np.abs(result['weights']) > 1e-08)

    def test_weights_change_from_nonzero_global(self):
        """Training modifies weights even when starting from non-zero globals."""
        n, d, c = (150, 3, 3)
        rng = np.random.default_rng(66)
        data = rng.standard_normal((n, d))
        labels = rng.integers(0, c, size=n)
        w_global = rng.standard_normal((d, c))
        original_w = w_global.copy()
        result = train_local(data, labels, w_global, local_epochs=5, lr=0.05, mu=0.0, batch_size=16, seed=0)
        assert not np.allclose(result['weights'], original_w)

    def test_proximal_term_pulls_toward_global(self):
        """With a large mu the local weights stay closer to w_global
        than with mu=0, because the proximal term penalises deviation."""
        n, d, c = (60, 3, 3)
        rng = np.random.default_rng(77)
        data = rng.standard_normal((n, d))
        labels = rng.integers(0, c, size=n)
        w_global = np.ones((d, c)) * 2.0
        r_far = train_local(data, labels, w_global, local_epochs=10, lr=0.1, mu=0.0, batch_size=16, seed=0)
        r_near = train_local(data, labels, w_global, local_epochs=10, lr=0.1, mu=1.0, batch_size=16, seed=0)
        dist_far = np.linalg.norm(r_far['weights'] - w_global)
        dist_near = np.linalg.norm(r_near['weights'] - w_global)
        assert dist_near < dist_far

    def test_loss_nonnegative(self):
        rng = np.random.default_rng(88)
        data = rng.standard_normal((50, 4))
        labels = rng.integers(0, 3, size=50)
        w_global = np.zeros((4, 3))
        result = train_local(data, labels, w_global, local_epochs=2, lr=0.01, mu=0.1, batch_size=16, seed=0)
        assert result['loss'] >= 0.0
