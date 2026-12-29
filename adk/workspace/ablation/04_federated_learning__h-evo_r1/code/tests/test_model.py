import numpy as np
import pytest
from model import EPSILON, INIT_BIAS_VALUE, INIT_WEIGHT_STD, LogisticRegression

class TestConstants:

    def test_init_weight_std_positive(self):
        assert isinstance(INIT_WEIGHT_STD, float)
        assert INIT_WEIGHT_STD > 0

    def test_init_bias_value_is_float(self):
        assert isinstance(INIT_BIAS_VALUE, float)

    def test_epsilon_small_positive(self):
        assert isinstance(EPSILON, float)
        assert 0 < EPSILON < 1e-06

class TestInit:

    def test_W_shape_and_dtype(self):
        model = LogisticRegression(5, 3, seed=42)
        assert isinstance(model.W, np.ndarray)
        assert model.W.shape == (5, 3)
        assert np.issubdtype(model.W.dtype, np.floating)

    def test_b_shape_and_dtype(self):
        model = LogisticRegression(5, 3, seed=42)
        assert isinstance(model.b, np.ndarray)
        assert model.b.shape == (3,)
        assert np.issubdtype(model.b.dtype, np.floating)

    def test_W_initially_small_values(self):
        model = LogisticRegression(10, 4, seed=42)
        assert np.all(np.abs(model.W) < 0.2)

    def test_b_initially_equals_bias_value(self):
        model = LogisticRegression(3, 2, seed=42)
        assert np.all(model.b == INIT_BIAS_VALUE)

    def test_different_shapes(self):
        m1 = LogisticRegression(10, 2, seed=1)
        m2 = LogisticRegression(3, 7, seed=2)
        assert m1.W.shape == (10, 2)
        assert m2.W.shape == (3, 7)

class TestForward:

    def test_output_shapes(self):
        model = LogisticRegression(5, 3, seed=42)
        X = np.random.rand(20, 5)
        logits, probs = model.forward(X)
        assert logits.shape == (20, 3)
        assert probs.shape == (20, 3)

    def test_probabilities_sum_to_one(self):
        model = LogisticRegression(4, 5, seed=42)
        X = np.random.rand(15, 4)
        _, probs = model.forward(X)
        assert np.allclose(probs.sum(axis=1), 1.0)

    def test_probabilities_nonnegative(self):
        model = LogisticRegression(3, 4, seed=42)
        X = np.random.rand(10, 3)
        _, probs = model.forward(X)
        assert np.all(probs >= 0)

    def test_logits_consistency(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(10, 4)
        logits, probs = model.forward(X)
        assert np.allclose(logits, X @ model.W + model.b)

    def test_empty_input(self):
        model = LogisticRegression(5, 3, seed=42)
        X = np.empty((0, 5))
        logits, probs = model.forward(X)
        assert logits.shape[0] == 0
        assert probs.shape[0] == 0

    def test_numerically_stable_with_large_input(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.array([[1000.0, -1000.0, 500.0], [-500.0, 200.0, -100.0]])
        logits, probs = model.forward(X)
        assert np.all(np.isfinite(probs))
        assert np.allclose(probs.sum(axis=1), 1.0)

class TestLoss:

    def test_loss_is_nonnegative_float(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(30, 4)
        y = np.random.randint(0, 3, size=30)
        loss_val = model.loss(X, y)
        assert isinstance(loss_val, float)
        assert loss_val >= 0.0

    def test_uniform_prediction_gives_log_n_classes(self):
        model = LogisticRegression(3, 5, seed=42)
        n_samples = 50
        X = np.zeros((n_samples, 3))
        y = np.zeros(n_samples, dtype=int)
        model.b[:] = 0.0
        loss_val = model.loss(X, y)
        expected = float(np.log(5))
        assert np.isclose(loss_val, expected, atol=1e-06)

    def test_empty_input_returns_zero(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.empty((0, 3))
        y = np.empty((0,), dtype=int)
        assert model.loss(X, y) == 0.0

    def test_loss_changes_with_weights(self):
        model = LogisticRegression(3, 2, seed=42)
        np.random.seed(42)
        X = np.random.rand(20, 3)
        y = np.random.randint(0, 2, size=20)
        loss1 = model.loss(X, y)
        model.W *= -1.0
        loss2 = model.loss(X, y)
        assert loss1 != loss2

class TestProximalLoss:

    def test_output_shapes_and_types(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        w_global = np.zeros((4, 3))
        result = model.proximal_loss(X, y, w_global, mu=0.1)
        assert isinstance(result, tuple)
        assert len(result) == 3
        loss_val, grad_W, grad_b = result
        assert isinstance(loss_val, float)
        assert grad_W.shape == (4, 3)
        assert grad_b.shape == (3,)

    def test_mu_zero_matches_standard_loss(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        w_global = np.random.rand(4, 3)
        std_loss = model.loss(X, y)
        prox_loss, _, _ = model.proximal_loss(X, y, w_global, mu=0.0)
        assert np.isclose(std_loss, prox_loss, atol=1e-08)

    def test_positive_mu_increases_loss(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.random.rand(10, 3)
        y = np.random.randint(0, 2, size=10)
        w_global = np.zeros((3, 2))
        base_loss = model.loss(X, y)
        prox_loss, _, _ = model.proximal_loss(X, y, w_global, mu=1.0)
        assert prox_loss >= base_loss

    def test_penalty_proportional_to_distance(self):
        model = LogisticRegression(2, 2, seed=42)
        X = np.random.rand(5, 2)
        y = np.random.randint(0, 2, size=5)
        w_far = model.W + 10.0
        w_close = model.W + 0.1
        loss_far, _, _ = model.proximal_loss(X, y, w_far, mu=1.0)
        loss_close, _, _ = model.proximal_loss(X, y, w_close, mu=1.0)
        assert loss_far > loss_close

    def test_empty_input_returns_prox_only(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.empty((0, 3))
        y = np.empty((0,), dtype=int)
        w_global = np.ones((3, 2))
        mu = 0.5
        loss_val, grad_W, grad_b = model.proximal_loss(X, y, w_global, mu=mu)
        expected_loss = mu * np.sum((model.W - w_global) ** 2)
        assert np.isclose(loss_val, expected_loss)
        assert np.allclose(grad_W, mu * (model.W - w_global))
        assert np.allclose(grad_b, 0.0)

    def test_gradient_nonzero(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        w_global = np.random.rand(4, 3)
        _, grad_W, grad_b = model.proximal_loss(X, y, w_global, mu=0.1)
        assert np.any(grad_W != 0)
        assert np.any(grad_b != 0)

class TestSGDStep:

    def test_return_dict_keys_and_types(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        w_global = np.zeros((4, 3))
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.0, w_global=w_global, batch_size=5, seed=0)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'W', 'b', 'loss', 'n_batches'}
        assert isinstance(result['W'], np.ndarray)
        assert isinstance(result['b'], np.ndarray)
        assert isinstance(result['loss'], float)
        assert isinstance(result['n_batches'], int)

    def test_n_batches_correct(self):
        model = LogisticRegression(3, 2, seed=42)
        n = 20
        X = np.random.rand(n, 3)
        y = np.random.randint(0, 2, size=n)
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.0, w_global=np.zeros((3, 2)), batch_size=5, seed=0)
        assert result['n_batches'] == 4

    def test_n_batches_with_remainder(self):
        model = LogisticRegression(3, 2, seed=42)
        n = 23
        X = np.random.rand(n, 3)
        y = np.random.randint(0, 2, size=n)
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.0, w_global=np.zeros((3, 2)), batch_size=5, seed=0)
        assert result['n_batches'] == 5

    def test_weights_updated_in_place(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        W_before = model.W.copy()
        b_before = model.b.copy()
        result = model.sgd_step(X, y, learning_rate=0.1, proximal_weight=0.0, w_global=np.zeros((4, 3)), batch_size=5, seed=0)
        assert np.array_equal(model.W, W_before)
        assert np.array_equal(model.b, b_before)
        assert not np.array_equal(result['W'], W_before)
        assert not np.array_equal(result['b'], b_before)

    def test_empty_input_no_modification(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.empty((0, 3))
        y = np.empty((0,), dtype=int)
        W_before = model.W.copy()
        b_before = model.b.copy()
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.0, w_global=np.zeros((3, 2)), batch_size=5, seed=0)
        assert np.array_equal(model.W, W_before)
        assert np.array_equal(model.b, b_before)
        assert result['loss'] == 0.0
        assert result['n_batches'] == 0
        assert np.array_equal(result['W'], W_before)
        assert np.array_equal(result['b'], b_before)

    def test_positive_grad_norm(self):
        model = LogisticRegression(3, 2, seed=42)
        X = np.random.rand(20, 3)
        y = np.random.randint(0, 2, size=20)
        W_before = model.W.copy()
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.0, w_global=np.zeros((3, 2)), batch_size=10, seed=0)
        assert not np.array_equal(result['W'], W_before)

    def test_loss_decreases_with_learning(self):
        model = LogisticRegression(4, 3, seed=42)
        np.random.seed(123)
        X = np.random.rand(40, 4)
        y = np.random.randint(0, 3, size=40)
        w_global = np.zeros((4, 3))
        initial_loss = model.loss(X, y)
        for i in range(30):
            result = model.sgd_step(X, y, learning_rate=0.1, proximal_weight=0.0, w_global=w_global, batch_size=10, seed=i)
            model.W = result['W'].copy()
            model.b = result['b'].copy()
        final_loss = model.loss(X, y)
        assert final_loss < initial_loss

    def test_loss_with_proximal_weight(self):
        model = LogisticRegression(4, 3, seed=42)
        X = np.random.rand(20, 4)
        y = np.random.randint(0, 3, size=20)
        w_global = np.random.rand(4, 3)
        W_before = model.W.copy()
        result = model.sgd_step(X, y, learning_rate=0.01, proximal_weight=0.1, w_global=w_global, batch_size=5, seed=0)
        assert result['n_batches'] == 4
        assert isinstance(result['loss'], float)
        assert result['loss'] >= 0.0
        assert not np.array_equal(result['W'], W_before)

    def test_sgd_step_gradient_formula_single_batch(self):
        model = LogisticRegression(4, 3, seed=42)
        np.random.seed(99)
        X = np.random.rand(10, 4)
        y = np.random.randint(0, 3, size=10)
        w_global = np.random.rand(4, 3)
        lr = 0.05
        mu = 0.1
        batch_size = 10
        seed = 0
        result = model.sgd_step(X, y, learning_rate=lr, proximal_weight=mu, w_global=w_global, batch_size=batch_size, seed=seed)
        n_batches = result['n_batches']
        rng = np.random.default_rng(seed)
        indices = rng.permutation(len(y))
        batch_idx = indices[:batch_size]
        X_batch = X[batch_idx]
        y_batch = y[batch_idx]
        logits, probs = model.forward(X_batch)
        one_hot = np.zeros((len(y_batch), 3))
        one_hot[np.arange(len(y_batch)), y_batch] = 1.0
        m = len(y_batch)
        grad_W_ce = X_batch.T @ (probs - one_hot) / m
        grad_b_ce = np.sum(probs - one_hot, axis=0) / m
        grad_W_total = grad_W_ce + mu / n_batches * (model.W - w_global)
        expected_W = model.W - lr * grad_W_total
        expected_b = model.b - lr * grad_b_ce
        assert np.allclose(result['W'], expected_W, atol=1e-10)
        assert np.allclose(result['b'], expected_b, atol=1e-10)
