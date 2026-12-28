"""Unit tests for server.py: select_clients, simulate_stragglers, aggregate."""
import numpy as np
import pytest
from server import select_clients, simulate_stragglers, aggregate

class TestSelectClients:

    def test_returns_correct_count(self) -> None:
        """Number of selected clients equals max(1, round(n_clients * fraction))."""
        rng = np.random.default_rng(42)
        n_clients = 20
        fraction = 0.3
        result = select_clients(n_clients, fraction, rng)
        expected_count = max(1, round(n_clients * fraction))
        assert len(result) == expected_count

    def test_all_indices_valid_and_unique(self) -> None:
        """Returned indices are unique integers from {0, …, n_clients-1}."""
        rng = np.random.default_rng(7)
        result = select_clients(50, 0.4, rng)
        assert len(result) == len(set(result))
        for idx in result:
            assert isinstance(idx, int)
            assert 0 <= idx < 50

    def test_fraction_one_returns_all_clients(self) -> None:
        """When fraction == 1.0 every client is returned."""
        rng = np.random.default_rng(0)
        n = 15
        result = select_clients(n, 1.0, rng)
        assert len(result) == n
        assert set(result) == set(range(n))

    def test_deterministic_with_same_rng_state(self) -> None:
        """Two calls with independently seeded generators (same seed) yield the same selection."""
        rng1 = np.random.default_rng(123)
        rng2 = np.random.default_rng(123)
        r1 = select_clients(30, 0.5, rng1)
        r2 = select_clients(30, 0.5, rng2)
        assert r1 == r2

    def test_empty_clients_returns_empty_list(self) -> None:
        """Edge case: n_clients == 0 returns an empty list."""
        rng = np.random.default_rng(0)
        result = select_clients(0, 0.5, rng)
        assert result == []

    def test_at_least_one_selected_when_fraction_small(self) -> None:
        """Even with a tiny fraction, at least one client is selected."""
        rng = np.random.default_rng(5)
        result = select_clients(10, 0.05, rng)
        assert len(result) >= 1

class TestSimulateStragglers:

    def test_returns_correct_count(self) -> None:
        """Length equals len(active) - floor(len(active) * straggler_frac)."""
        rng = np.random.default_rng(42)
        active = list(range(10))
        straggler_frac = 0.3
        result = simulate_stragglers(active, straggler_frac, rng)
        expected_len = len(active) - int(len(active) * straggler_frac)
        assert len(result) == expected_len

    def test_preserves_relative_order(self) -> None:
        """Surviving indices keep their original relative order."""
        rng = np.random.default_rng(99)
        active = [3, 1, 4, 0, 5, 9, 2, 6]
        result = simulate_stragglers(active, 0.25, rng)
        indices_in_active = []
        a_copy = list(active)
        for val in result:
            pos = a_copy.index(val)
            indices_in_active.append(pos)
            a_copy.pop(pos)
        assert indices_in_active == sorted(indices_in_active)
        assert set(result).issubset(set(active))

    def test_zero_straggler_frac_returns_full_list(self) -> None:
        """When straggler_frac is 0.0 the full list is returned unchanged."""
        rng = np.random.default_rng(0)
        active = [0, 1, 2, 3, 4]
        result = simulate_stragglers(active, 0.0, rng)
        assert result == active

    def test_at_least_one_survivor_for_high_frac(self) -> None:
        """When straggler_frac would remove all, at least one client remains."""
        rng = np.random.default_rng(7)
        active = [0, 1, 2]
        result = simulate_stragglers(active, 1.0, rng)
        assert len(result) >= 1

    def test_empty_active_returns_empty(self) -> None:
        """When active is empty, returns an empty list."""
        rng = np.random.default_rng(0)
        result = simulate_stragglers([], 0.5, rng)
        assert result == []

    def test_deterministic_with_same_seed(self) -> None:
        """Same rng seed produces same surviving set."""
        r1 = simulate_stragglers(list(range(20)), 0.3, np.random.default_rng(55))
        r2 = simulate_stragglers(list(range(20)), 0.3, np.random.default_rng(55))
        assert r1 == r2

    def test_all_survivors_are_from_active(self) -> None:
        """Every returned client index belongs to the original active list."""
        rng = np.random.default_rng(13)
        active = [5, 12, 3, 8]
        result = simulate_stragglers(active, 0.5, rng)
        for idx in result:
            assert idx in active

    def test_ordering_preserved_nontrivial(self) -> None:
        """Result is a subsequence of active (order preserved)."""
        rng = np.random.default_rng(2023)
        active = [10, 20, 30, 40, 50, 60, 70]
        result = simulate_stragglers(active, 0.4, rng)
        indices_in_active = []
        used = 0
        a_copy = list(active)
        for val in result:
            pos = a_copy.index(val)
            indices_in_active.append(pos)
            a_copy.pop(pos)
        assert indices_in_active == sorted(indices_in_active)

class TestAggregate:

    def test_weighted_average_correctness(self) -> None:
        """Weighted average of two models with known weights."""
        w1 = np.array([[1.0, 2.0], [3.0, 4.0]])
        b1 = np.array([0.5, 1.0])
        w2 = np.array([[3.0, 4.0], [5.0, 6.0]])
        b2 = np.array([1.5, 2.0])
        weights = [0.3, 0.7]
        W, b = aggregate([(w1, b1), (w2, b2)], weights)
        expected_W = 0.3 * w1 + 0.7 * w2
        expected_b = 0.3 * b1 + 0.7 * b2
        assert np.allclose(W, expected_W)
        assert np.allclose(b, expected_b)

    def test_equal_weights_gives_mean(self) -> None:
        """Equal weights produce the arithmetic mean of models."""
        w1 = np.array([[1.0, 0.0], [0.0, 1.0]])
        b1 = np.array([1.0, 0.0])
        w2 = np.array([[3.0, 2.0], [1.0, 4.0]])
        b2 = np.array([2.0, 3.0])
        W, b = aggregate([(w1, b1), (w2, b2)], [1.0, 1.0])
        assert np.allclose(W, (w1 + w2) / 2.0)
        assert np.allclose(b, (b1 + b2) / 2.0)

    def test_output_shapes_match_input(self) -> None:
        """Returned W and b have the same shapes as input models."""
        n_features, n_classes = (5, 3)
        w1 = np.zeros((n_features, n_classes))
        b1 = np.zeros(n_classes)
        w2 = np.ones((n_features, n_classes))
        b2 = np.ones(n_classes)
        W, b = aggregate([(w1, b1), (w2, b2)], [2.0, 3.0])
        assert W.shape == (n_features, n_classes)
        assert b.shape == (n_classes,)

    def test_weights_not_summing_to_one_are_normalized(self) -> None:
        """Weights that do not sum to 1.0 are normalized internally."""
        w1 = np.array([[2.0]])
        b1 = np.array([1.0])
        w2 = np.array([[4.0]])
        b2 = np.array([3.0])
        W, b = aggregate([(w1, b1), (w2, b2)], [2.0, 6.0])
        expected_W = 0.25 * w1 + 0.75 * w2
        expected_b = 0.25 * b1 + 0.75 * b2
        assert np.allclose(W, expected_W)
        assert np.allclose(b, expected_b)

    def test_single_model_returns_same(self) -> None:
        """Aggregating a single model returns that model (regardless of weight value)."""
        w1 = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
        b1 = np.array([0.1, 0.2])
        W, b = aggregate([(w1, b1)], [5.0])
        assert np.allclose(W, w1)
        assert np.allclose(b, b1)

    def test_all_zero_weights_returns_unweighted_mean(self) -> None:
        """When all weights are zero, returns the unweighted arithmetic mean."""
        w1 = np.array([[1.0], [2.0]])
        b1 = np.array([10.0])
        w2 = np.array([[3.0], [4.0]])
        b2 = np.array([20.0])
        W, b = aggregate([(w1, b1), (w2, b2)], [0.0, 0.0])
        assert np.allclose(W, (w1 + w2) / 2.0)
        assert np.allclose(b, (b1 + b2) / 2.0)

    def test_empty_models_raises_value_error(self) -> None:
        """Empty models list raises ValueError."""
        with pytest.raises(ValueError):
            aggregate([], [])

    def test_multiple_models_weighted(self) -> None:
        """Correct aggregation of three models with varied weights."""
        w1 = np.ones((2, 3))
        b1 = np.ones(3)
        w2 = np.zeros((2, 3))
        b2 = np.zeros(3)
        w3 = np.full((2, 3), 2.0)
        b3 = np.full(3, 3.0)
        weights = [1.0, 2.0, 3.0]
        total = 6.0
        W, b = aggregate([(w1, b1), (w2, b2), (w3, b3)], weights)
        expected_W = (1.0 * w1 + 2.0 * w2 + 3.0 * w3) / total
        expected_b = (1.0 * b1 + 2.0 * b2 + 3.0 * b3) / total
        assert np.allclose(W, expected_W)
        assert np.allclose(b, expected_b)
