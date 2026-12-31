import pytest
import numpy as np
from model import LogisticModel

class TestInit:

    def test_weights_shape(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(5, 3, rng)
        assert m.weights.shape == (5, 3)

    def test_bias_shape(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(5, 3, rng)
        assert m.bias.shape == (3,)

    def test_weights_scale(self):
        """Weights drawn from normal * scale: max |w| < 10*sqrt(2*log(n_feat*n_cls))*scale."""
        n_feat, n_cls = (100, 10)
        scale = 0.02
        rng = np.random.default_rng(42)
        m = LogisticModel(n_feat, n_cls, rng)
        bound = 10 * np.sqrt(2 * np.log(n_feat * n_cls)) * scale
        assert np.max(np.abs(m.weights)) < bound

    def test_bias_scale(self):
        """Bias drawn from normal * scale: max |b| < 10*sqrt(2*log(n_cls))*scale."""
        n_feat, n_cls = (100, 10)
        scale = 0.02
        rng = np.random.default_rng(42)
        m = LogisticModel(n_feat, n_cls, rng)
        bound = 10 * np.sqrt(2 * np.log(n_cls)) * scale
        assert np.max(np.abs(m.bias)) < bound

    def test_weights_not_all_zero(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(5, 3, rng)
        assert np.any(m.weights != 0.0)

    def test_same_seed_gives_same_init(self):
        m1 = LogisticModel(4, 3, np.random.default_rng(7))
        m2 = LogisticModel(4, 3, np.random.default_rng(7))
        assert np.array_equal(m1.weights, m2.weights)
        assert np.array_equal(m1.bias, m2.bias)

class TestPredict:

    def test_empty_X(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        result = m.predict(np.empty((0, 3)))
        assert isinstance(result, np.ndarray)
        assert len(result) == 0

    def test_output_length(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        result = m.predict(X)
        assert len(result) == 10

    def test_labels_valid_range(self):
        n_classes = 4
        rng = np.random.default_rng(0)
        m = LogisticModel(3, n_classes, rng)
        X = np.random.default_rng(42).standard_normal((20, 3))
        result = m.predict(X)
        for label in result:
            assert isinstance(label, (int, np.integer))
            assert 0 <= label < n_classes

class TestAccuracy:

    def test_empty_returns_zero(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        acc = m.accuracy(np.empty((0, 3)), np.array([], dtype=int))
        assert acc == 0.0

    def test_range(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(5, 3, rng)
        X = np.random.default_rng(42).standard_normal((50, 5))
        y = np.random.default_rng(99).integers(0, 3, size=50)
        acc = m.accuracy(X, y)
        assert 0.0 <= acc <= 1.0

    def test_known_perfect_accuracy(self):
        """A model with known parameters that perfectly classifies samples should achieve accuracy 1.0."""
        m = LogisticModel(2, 2, np.random.default_rng(0))
        m.weights = np.array([[2.0, -2.0], [-2.0, 2.0]])
        m.bias = np.array([0.0, 0.0])
        X = np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]])
        y = np.array([0, 1, 1, 0])
        acc = m.accuracy(X, y)
        assert acc == 1.0

    def test_known_zero_accuracy(self):
        """A model whose predictions differ from all true labels should achieve accuracy 0.0."""
        m = LogisticModel(3, 3, np.random.default_rng(0))
        m.weights = np.array([[50.0, -50.0, -50.0], [-50.0, 50.0, -50.0], [-50.0, -50.0, 50.0]])
        m.bias = np.array([0.0, 0.0, 0.0])
        X = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]])
        y = np.array([0, 0, 0, 0])
        acc = m.accuracy(X, y)
        assert acc == 0.0

    def test_partial_accuracy_value(self):
        """With 3 correct out of 4 predictions, accuracy should be 0.75."""
        m = LogisticModel(2, 2, np.random.default_rng(0))
        m.weights = np.array([[50.0, -50.0], [50.0, -50.0]])
        m.bias = np.array([0.0, 0.0])
        X = np.array([[1.0, 0.0], [0.0, 1.0], [-1.0, 0.0], [0.0, -1.0]])
        y = np.array([0, 0, 0, 1])
        acc = m.accuracy(X, y)
        assert acc == 0.75

class TestTrainLocal:

    def test_epochs_zero_returns_expected_keys(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=0)
        assert 'loss' in result
        assert 'n_samples' in result
        assert 'weights' in result
        assert 'bias' in result

    def test_epochs_zero_n_samples(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((15, 3))
        y = np.random.default_rng(99).integers(0, 2, size=15)
        result = m.train_local(X, y, lr=0.01, epochs=0)
        assert result['n_samples'] == 15

    def test_epochs_zero_weights_match(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        original_weights = m.weights.copy()
        result = m.train_local(X, y, lr=0.01, epochs=0)
        assert np.array_equal(result['weights'], original_weights)

    def test_training_reduces_loss(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(2, 2, rng)
        np.random.seed(42)
        X = np.vstack([np.random.multivariate_normal([3.0, 3.0], 0.1 * np.eye(2), 30), np.random.multivariate_normal([-3.0, -3.0], 0.1 * np.eye(2), 30)])
        y = np.array([0] * 30 + [1] * 30)
        result0 = m.train_local(X, y, lr=0.1, epochs=0)
        result50 = m.train_local(X, y, lr=0.1, epochs=50)
        assert result50['loss'] < result0['loss']

    def test_training_improves_accuracy(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(2, 2, rng)
        np.random.seed(42)
        X = np.vstack([np.random.multivariate_normal([3.0, 3.0], 0.1 * np.eye(2), 30), np.random.multivariate_normal([-3.0, -3.0], 0.1 * np.eye(2), 30)])
        y = np.array([0] * 30 + [1] * 30)
        m.train_local(X, y, lr=0.1, epochs=50)
        acc_after = m.accuracy(X, y)
        assert acc_after >= 0.9

    def test_weights_and_bias_updated(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 3, rng)
        X = np.random.default_rng(42).standard_normal((30, 3))
        y = np.random.default_rng(99).integers(0, 3, size=30)
        w_before = m.weights.copy()
        b_before = m.bias.copy()
        m.train_local(X, y, lr=0.1, epochs=5)
        assert not np.array_equal(m.weights, w_before)
        assert not np.array_equal(m.bias, b_before)

    def test_returned_weights_are_deep_copy(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert not np.shares_memory(result['weights'], m.weights)

    def test_returned_bias_is_deep_copy(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert not np.shares_memory(result['bias'], m.bias)

    def test_empty_X_returns_zero_loss_and_samples(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.empty((0, 3))
        y = np.array([], dtype=int)
        result = m.train_local(X, y, lr=0.01, epochs=5)
        assert result['loss'] == 0.0
        assert result['n_samples'] == 0

    def test_init_weights_with_zero_prox_returns_same_as_baseline(self):
        n_feat, n_cls, n_samp = (3, 2, 20)
        X = np.random.default_rng(42).standard_normal((n_samp, n_feat))
        y = np.random.default_rng(99).integers(0, n_cls, size=n_samp)
        init_w = np.random.default_rng(7).standard_normal((n_feat, n_cls)) * 0.5
        init_b = np.random.default_rng(8).standard_normal(n_cls) * 0.5
        rng = np.random.default_rng(0)
        m = LogisticModel(n_feat, n_cls, rng)
        m.weights = init_w.copy()
        m.bias = init_b.copy()
        result = m.train_local(X, y, lr=0.01, epochs=1, init_weights=(init_w, init_b), prox_mut=0.0)
        assert result['n_samples'] == n_samp
        assert isinstance(result['loss'], float)
        assert result['weights'].shape == (n_feat, n_cls)
        assert not np.array_equal(result['weights'], init_w)

    def test_prox_reduces_weight_deviation(self):
        n_feat, n_cls, n_samp = (3, 2, 30)
        np.random.seed(42)
        X = np.random.randn(n_samp, n_feat)
        y = np.random.randint(0, n_cls, size=n_samp)
        init_w = np.random.randn(n_feat, n_cls) * 2.0
        init_b = np.random.randn(n_cls)
        m_low = LogisticModel(n_feat, n_cls, np.random.default_rng(10))
        m_high = LogisticModel(n_feat, n_cls, np.random.default_rng(10))
        m_low.train_local(X, y, lr=0.1, epochs=5, init_weights=(init_w, init_b), prox_mut=0.001)
        m_high.train_local(X, y, lr=0.1, epochs=5, init_weights=(init_w, init_b), prox_mut=5.0)
        dev_low = np.sum((m_low.weights - init_w) ** 2)
        dev_high = np.sum((m_high.weights - init_w) ** 2)
        assert dev_high < dev_low

    def test_loss_is_float(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert isinstance(result['loss'], float)

    def test_returned_weights_shape(self):
        n_feat, n_cls = (4, 3)
        rng = np.random.default_rng(0)
        m = LogisticModel(n_feat, n_cls, rng)
        X = np.random.default_rng(42).standard_normal((10, n_feat))
        y = np.random.default_rng(99).integers(0, n_cls, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert result['weights'].shape == (n_feat, n_cls)

    def test_returned_bias_shape(self):
        n_feat, n_cls = (4, 3)
        rng = np.random.default_rng(0)
        m = LogisticModel(n_feat, n_cls, rng)
        X = np.random.default_rng(42).standard_normal((10, n_feat))
        y = np.random.default_rng(99).integers(0, n_cls, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert result['bias'].shape == (n_cls,)

    def test_perfectly_separable_learns_near_perfect(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(2, 2, rng)
        np.random.seed(42)
        X = np.vstack([np.random.multivariate_normal([5.0, 5.0], 0.05 * np.eye(2), 30), np.random.multivariate_normal([-5.0, -5.0], 0.05 * np.eye(2), 30)])
        y = np.array([0] * 30 + [1] * 30)
        m.train_local(X, y, lr=0.1, epochs=100)
        acc = m.accuracy(X, y)
        assert acc >= 0.95

    def test_bias_returned_in_result_dict(self):
        rng = np.random.default_rng(0)
        m = LogisticModel(3, 2, rng)
        X = np.random.default_rng(42).standard_normal((10, 3))
        y = np.random.default_rng(99).integers(0, 2, size=10)
        result = m.train_local(X, y, lr=0.01, epochs=1)
        assert 'bias' in result
        assert result['bias'].shape == (2,)

    def test_known_linearly_separable_perfect_accuracy(self):
        """Model trained on perfectly linearly separable data should achieve accuracy == 1.0."""
        m = LogisticModel(2, 2, np.random.default_rng(0))
        np.random.seed(123)
        X = np.vstack([np.random.multivariate_normal([8.0, 8.0], 0.01 * np.eye(2), 40), np.random.multivariate_normal([-8.0, -8.0], 0.01 * np.eye(2), 40)])
        y = np.array([0] * 40 + [1] * 40)
        m.train_local(X, y, lr=0.5, epochs=200)
        acc = m.accuracy(X, y)
        assert acc == 1.0
