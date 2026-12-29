import pytest
import numpy as np
from server import select_clients, select_stragglers, aggregate


class TestSelectClients:
    def test_returns_correct_number_of_clients(self):
        """select_clients returns exactly round(fraction * n_clients) indices."""
        rng = np.random.default_rng(42)
        n_clients = 10
        fraction = 0.3
        selected = select_clients(n_clients, fraction, rng)
        assert len(selected) == round(fraction * n_clients)

    def test_all_indices_in_valid_range(self):
        """All returned indices are in [0, n_clients)."""
        rng = np.random.default_rng(123)
        n_clients = 20
        selected = select_clients(n_clients, 0.5, rng)
        for idx in selected:
            assert 0 <= idx < n_clients

    def test_indices_are_distinct_and_sorted(self):
        """Returned list is sorted and contains no duplicates."""
        rng = np.random.default_rng(7)
        selected = select_clients(15, 0.4, rng)
        assert selected == sorted(selected)
        assert len(selected) == len(set(selected))

    def test_fraction_one_returns_all_clients(self):
        """When fraction == 1.0, returns list(range(n_clients))."""
        rng = np.random.default_rng(0)
        n_clients = 8
        selected = select_clients(n_clients, 1.0, rng)
        assert selected == list(range(n_clients))

    def test_zero_clients_returns_empty_list(self):
        """When n_clients == 0, returns an empty list."""
        rng = np.random.default_rng(0)
        selected = select_clients(0, 0.5, rng)
        assert selected == []

    def test_determinism_with_same_seed(self):
        """Same rng seed produces identical output."""
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        result1 = select_clients(10, 0.3, rng1)
        result2 = select_clients(10, 0.3, rng2)
        assert result1 == result2

    def test_raises_on_zero_fraction(self):
        """Raises ValueError when fraction is 0 (outside (0, 1])."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_clients(10, 0.0, rng)

    def test_raises_on_negative_fraction(self):
        """Raises ValueError when fraction is negative."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_clients(10, -0.5, rng)

    def test_raises_on_fraction_above_one(self):
        """Raises ValueError when fraction > 1."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_clients(10, 1.5, rng)

    def test_positive_test_different_clients_selected(self):
        """With enough clients and a fresh rng, selection is non-empty and non-trivial."""
        rng = np.random.default_rng(55)
        selected = select_clients(100, 0.3, rng)
        assert len(selected) == 30
        # Not all clients selected (partial participation)
        assert len(selected) < 100


class TestSelectStragglers:
    def test_returns_correct_number_of_stragglers(self):
        """select_stragglers returns floor(fraction * len(active_clients)) indices."""
        rng = np.random.default_rng(42)
        active = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        stragglers = select_stragglers(active, 0.3, rng)
        assert len(stragglers) == int(0.3 * len(active))

    def test_stragglers_drawn_from_active_clients(self):
        """Every straggler index is in the active_clients list."""
        rng = np.random.default_rng(10)
        active = [2, 5, 7, 11, 13]
        stragglers = select_stragglers(active, 0.4, rng)
        for idx in stragglers:
            assert idx in active

    def test_stragglers_are_distinct(self):
        """No duplicates in the returned stragglers list."""
        rng = np.random.default_rng(77)
        active = list(range(20))
        stragglers = select_stragglers(active, 0.35, rng)
        assert len(stragglers) == len(set(stragglers))

    def test_fraction_zero_returns_empty(self):
        """When fraction == 0.0, returns an empty list (no stragglers)."""
        rng = np.random.default_rng(0)
        stragglers = select_stragglers([0, 1, 2, 3], 0.0, rng)
        assert stragglers == []

    def test_empty_active_clients_returns_empty(self):
        """When active_clients is empty, returns an empty list."""
        rng = np.random.default_rng(0)
        stragglers = select_stragglers([], 0.5, rng)
        assert stragglers == []

    def test_determinism_with_same_seed(self):
        """Same rng seed produces identical output."""
        rng1 = np.random.default_rng(50)
        rng2 = np.random.default_rng(50)
        active = [1, 3, 5, 7, 9]
        result1 = select_stragglers(active, 0.4, rng1)
        result2 = select_stragglers(active, 0.4, rng2)
        assert result1 == result2

    def test_raises_on_fraction_one(self):
        """Raises ValueError when fraction is 1.0 (outside [0, 1))."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_stragglers([0, 1, 2], 1.0, rng)

    def test_raises_on_negative_fraction(self):
        """Raises ValueError when fraction is negative."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_stragglers([0, 1, 2], -0.1, rng)

    def test_raises_on_fraction_above_one(self):
        """Raises ValueError when fraction >= 1."""
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            select_stragglers([0, 1], 1.5, rng)

    def test_positive_test_stragglers_identified(self):
        """With a non-trivial fraction, some but not all clients drop out."""
        rng = np.random.default_rng(33)
        active = list(range(50))
        stragglers = select_stragglers(active, 0.2, rng)
        assert len(stragglers) == 10
        assert len(stragglers) < len(active)


class TestAggregate:
    def test_output_shape_matches_input_matrices(self):
        """Result shape equals the shape of each input 2-D matrix."""
        weights = [np.array([[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]),
                   np.array([[7.0, 8.0, 9.0], [10.0, 11.0, 12.0]])]
        sizes = [10, 20]
        result = aggregate(weights, sizes)
        assert result.shape == weights[0].shape

    def test_equal_sizes_uniform_average(self):
        """With equal client_sizes, result is the simple mean of weight matrices."""
        weights = [np.array([[1.0, 0.0], [0.0, 1.0]]),
                   np.array([[3.0, 6.0], [-2.0, 4.0]])]
        sizes = [5, 5]
        result = aggregate(weights, sizes)
        expected = np.array([[2.0, 3.0], [-1.0, 2.5]])
        assert np.allclose(result, expected)

    def test_weighted_average_correctness(self):
        """Result matches size-weighted average computation."""
        weights = [np.array([[1.0, 2.0], [0.5, 1.5]]),
                   np.array([[3.0, 4.0], [-1.0, 2.0]])]
        sizes = [1, 3]
        result = aggregate(weights, sizes)
        # Weighted: (1*[[1,2],[0.5,1.5]] + 3*[[3,4],[-1,2]]) / 4
        expected = np.array([[10.0, 14.0], [-2.5, 7.5]]) / 4.0
        assert np.allclose(result, expected)

    def test_single_client(self):
        """With a single client, result equals that client's weight matrix."""
        w = np.array([[5.0, -3.0, 0.0], [1.0, 2.0, -1.0]])
        weights = [w]
        sizes = [100]
        result = aggregate(weights, sizes)
        assert np.allclose(result, w)

    def test_raises_on_mismatched_lengths(self):
        """Raises ValueError when client_weights and client_sizes differ in length."""
        weights = [np.array([[1.0, 2.0], [3.0, 4.0]]),
                   np.array([[5.0, 6.0], [7.0, 8.0]])]
        sizes = [10]
        with pytest.raises(ValueError):
            aggregate(weights, sizes)

    def test_zero_total_size_returns_zero_matrix(self):
        """When sum of client_sizes is zero, returns a zero matrix (no error)."""
        shape = (2, 3)
        weights = [np.zeros(shape), np.zeros(shape)]
        sizes = [0, 0]
        result = aggregate(weights, sizes)
        expected = np.zeros(shape)
        assert np.allclose(result, expected)

    def test_raises_on_empty_client_weights(self):
        """Raises ValueError when client_weights is empty."""
        with pytest.raises(ValueError):
            aggregate([], [])

    def test_heavy_client_dominates(self):
        """A client with much larger size dominates the average."""
        weights = [np.array([[1.0, 0.0], [0.0, 1.0]]),
                   np.array([[9.0, 10.0], [8.0, 7.0]])]
        sizes = [1, 99]
        result = aggregate(weights, sizes)
        # Heavy client should pull result close to its weights
        assert result[0, 0] > 5.0
        assert result[0, 1] > 5.0
        assert result[1, 0] > 5.0
        assert result[1, 1] > 5.0

    def test_result_is_numpy_ndarray(self):
        """Result is a numpy ndarray, not a plain list."""
        weights = [np.array([[1.0, 2.0], [3.0, 4.0]]),
                   np.array([[5.0, 6.0], [7.0, 8.0]])]
        sizes = [10, 10]
        result = aggregate(weights, sizes)
        assert isinstance(result, np.ndarray)

    def test_positive_test_weighted_average_differs_from_unweighted(self):
        """Weighted average differs from unweighted when sizes are unequal."""
        weights = [np.array([[0.0, 0.0], [0.0, 0.0]]),
                   np.array([[10.0, 10.0], [10.0, 10.0]])]
        sizes = [1, 1]
        result_equal = aggregate(weights, sizes)
        sizes_unequal = [1, 9]
        result_unequal = aggregate(weights, sizes_unequal)
        assert not np.allclose(result_equal, result_unequal)
