import numpy as np
import pytest
from model import init_weights, forward, cross_entropy_loss, accuracy

class TestInitWeights:

    def test_returns_tuple_of_two_arrays(self):
        result = init_weights(5, 3, seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 2
        W, b = result
        assert isinstance(W, np.ndarray)
        assert isinstance(b, np.ndarray)

    def test_shapes(self):
        n_features, n_classes = (7, 4)
        W, b = init_weights(n_features, n_classes, seed=1)
        assert W.shape == (n_features, n_classes)
        assert b.shape == (n_classes,)

    def test_reproducibility_with_same_seed(self):
        W1, b1 = init_weights(5, 3, seed=123)
        W2, b2 = init_weights(5, 3, seed=123)
        assert np.array_equal(W1, W2)
        assert np.array_equal(b1, b2)

    def test_different_seeds_give_different_weights(self):
        W1, b1 = init_weights(5, 3, seed=10)
        W2, b2 = init_weights(5, 3, seed=20)
        assert not np.array_equal(W1, W2)

    def test_scale_parameter(self):
        W, b = init_weights(10, 5, seed=0, scale=100.0)
        assert W.shape == (10, 5)
        assert np.std(W) > 10.0

    def test_default_scale_is_he(self):
        n_features, n_classes = (8, 4)
        W, _ = init_weights(n_features, n_classes, seed=7)
        expected_std = np.sqrt(2.0 / (n_features + n_classes))
        assert abs(np.std(W) - expected_std) < 0.3

    def test_edge_case_n_features_1(self):
        W, b = init_weights(1, 3, seed=0)
        assert W.shape == (1, 3)
        assert b.shape == (3,)
        assert W.ndim == 2

    def test_edge_case_n_classes_1(self):
        W, b = init_weights(4, 1, seed=0)
        assert W.shape == (4, 1)
        assert b.shape == (1,)
        assert b.ndim == 1

class TestForward:

    def test_output_shape(self):
        W, b = init_weights(5, 3, seed=0)
        X = np.random.default_rng(1).standard_normal((10, 5))
        probs = forward(W, b, X)
        assert probs.shape == (10, 3)

    def test_rows_sum_to_one(self):
        W, b = init_weights(4, 3, seed=0)
        X = np.random.default_rng(2).standard_normal((8, 4))
        probs = forward(W, b, X)
        row_sums = probs.sum(axis=1)
        assert np.allclose(row_sums, 1.0)

    def test_entries_in_unit_interval(self):
        W, b = init_weights(4, 3, seed=0)
        X = np.random.default_rng(3).standard_normal((6, 4))
        probs = forward(W, b, X)
        assert np.all(probs > 0)
        assert np.all(probs < 1)

    def test_logit_shift_does_not_change_output(self):
        W, b = init_weights(3, 2, seed=0)
        X = np.random.default_rng(4).standard_normal((5, 3))
        probs1 = forward(W, b, X)
        probs2 = forward(W, b + 100.0, X)
        assert np.allclose(probs1, probs2, atol=1e-10)

    def test_single_row(self):
        W, b = init_weights(3, 4, seed=0)
        X = np.random.default_rng(5).standard_normal((1, 3))
        probs = forward(W, b, X)
        assert probs.shape == (1, 4)
        assert np.allclose(probs.sum(), 1.0)

    def test_zero_rows(self):
        W, b = init_weights(3, 4, seed=0)
        X = np.empty((0, 3))
        probs = forward(W, b, X)
        assert probs.shape == (0, 4)

class TestCrossEntropyLoss:

    def test_returns_float(self):
        probs = np.array([[0.7, 0.2, 0.1], [0.1, 0.8, 0.1]])
        y = np.array([0, 1])
        loss = cross_entropy_loss(probs, y)
        assert isinstance(loss, float)

    def test_non_negative(self):
        rng = np.random.default_rng(10)
        probs = rng.dirichlet(np.ones(4), size=20)
        y = rng.integers(0, 4, size=20)
        assert cross_entropy_loss(probs, y) >= 0.0

    def test_perfect_prediction_lower_loss(self):
        probs_good = np.array([[0.99, 0.005, 0.005], [0.99, 0.005, 0.005]])
        probs_bad = np.array([[0.33, 0.33, 0.34], [0.33, 0.33, 0.34]])
        y = np.array([0, 0])
        assert cross_entropy_loss(probs_good, y) < cross_entropy_loss(probs_bad, y)

    def test_zero_samples(self):
        probs = np.empty((0, 3))
        y = np.empty((0,), dtype=int)
        assert cross_entropy_loss(probs, y) == 0.0

    def test_reference_value_single_sample(self):
        probs = np.array([[0.5, 0.5]])
        y = np.array([0])
        expected = -np.log(0.5)
        assert abs(cross_entropy_loss(probs, y) - expected) < 1e-09

    def test_clamping_near_zero_probabilities(self):
        probs = np.array([[1.0 - 1e-15, 1e-15]])
        y = np.array([1])
        loss = cross_entropy_loss(probs, y)
        assert np.isfinite(loss)

class TestAccuracy:

    def test_returns_float(self):
        probs = np.array([[0.8, 0.2], [0.3, 0.7]])
        y = np.array([0, 1])
        acc = accuracy(probs, y)
        assert isinstance(acc, float)

    def test_perfect_accuracy(self):
        probs = np.array([[0.9, 0.05, 0.05], [0.1, 0.8, 0.1], [0.1, 0.1, 0.8]])
        y = np.array([0, 1, 2])
        assert accuracy(probs, y) == 1.0

    def test_zero_accuracy(self):
        probs = np.array([[0.1, 0.1, 0.8], [0.1, 0.1, 0.8], [0.1, 0.1, 0.8]])
        y = np.array([0, 1, 0])
        assert accuracy(probs, y) == 0.0

    def test_partial_accuracy(self):
        probs = np.array([[0.8, 0.2], [0.8, 0.2], [0.2, 0.8]])
        y = np.array([0, 1, 0])
        assert abs(accuracy(probs, y) - 1.0 / 3.0) < 1e-09

    def test_range(self):
        rng = np.random.default_rng(42)
        probs = rng.dirichlet(np.ones(5), size=50)
        y = rng.integers(0, 5, size=50)
        acc = accuracy(probs, y)
        assert 0.0 <= acc <= 1.0

    def test_zero_samples(self):
        probs = np.empty((0, 3))
        y = np.empty((0,), dtype=int)
        assert accuracy(probs, y) == 0.0
