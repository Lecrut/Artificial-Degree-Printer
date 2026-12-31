import numpy as np
import pytest
from server import select_clients, apply_stragglers, aggregate

class TestSelectClients:

    def test_deterministic_with_same_seed(self):
        """Two calls with identical arguments produce the same sorted list."""
        a = select_clients(100, 0.5, seed=42)
        b = select_clients(100, 0.5, seed=42)
        assert a == b

    def test_count_matches_fraction(self):
        """Returns exactly max(1, int(n_clients * fraction_selected)) clients."""
        n, frac = (100, 0.3)
        result = select_clients(n, frac, seed=1)
        assert len(result) == max(1, int(n * frac))

    def test_sorted_and_distinct(self):
        """Result is sorted in ascending order with no duplicates."""
        result = select_clients(50, 0.5, seed=7)
        assert result == sorted(result)
        assert len(result) == len(set(result))

    def test_all_within_valid_range(self):
        """Every returned index is in range(n_clients)."""
        n = 20
        result = select_clients(n, 0.4, seed=3)
        assert all((0 <= idx < n for idx in result))

    def test_fraction_one_selects_all(self):
        """When fraction_selected >= 1.0 every client is returned."""
        n = 10
        result = select_clients(n, 1.0, seed=99)
        assert len(result) == n
        assert set(result) == set(range(n))

    def test_fraction_very_small_selects_at_least_one(self):
        """A very small fraction still yields at least one client."""
        result = select_clients(10, 0.01, seed=5)
        assert len(result) >= 1

    def test_zero_clients_returns_empty(self):
        """When n_clients is zero an empty list is returned."""
        assert select_clients(0, 0.5, seed=0) == []

    def test_positive_selection_nonzero_clients(self):
        """For positive client count and positive fraction the result is non-empty."""
        result = select_clients(20, 0.5, seed=11)
        assert len(result) > 0

    def test_different_seeds_produce_different_selections(self):
        """Different seeds produce different client selections (non-vacuous)."""
        a = select_clients(100, 0.5, seed=1)
        b = select_clients(100, 0.5, seed=2)
        assert a != b

class TestApplyStragglers:

    def test_deterministic_with_same_seed(self):
        """Two calls with identical arguments produce the same surviving indices."""
        selected = [0, 2, 4, 6, 8]
        a = apply_stragglers(selected, 0.2, seed=42)
        b = apply_stragglers(selected, 0.2, seed=42)
        assert a == b

    def test_zero_rate_returns_full_list(self):
        """straggler_rate of 0.0 keeps every selected client."""
        selected = [1, 3, 5, 7]
        assert apply_stragglers(selected, 0.0, seed=1) == selected

    def test_sorted_and_distinct(self):
        """Surviving indices are sorted and unique."""
        selected = [5, 3, 9, 1, 7]
        result = apply_stragglers(selected, 0.3, seed=8)
        assert result == sorted(result)
        assert len(result) == len(set(result))

    def test_subset_of_selected(self):
        """Surviving clients are a subset of the originally selected ones."""
        selected = [0, 2, 4, 6, 8, 10]
        result = apply_stragglers(selected, 0.3, seed=2)
        assert set(result).issubset(set(selected))

    def test_correct_number_removed(self):
        """Exactly int(len(selected) * straggler_rate) clients are removed."""
        selected = list(range(20))
        rate = 0.25
        result = apply_stragglers(selected, rate, seed=17)
        expected_survivors = len(selected) - int(len(selected) * rate)
        assert len(result) == expected_survivors

    def test_empty_selected_returns_empty(self):
        """An empty selection yields an empty result."""
        assert apply_stragglers([], 0.5, seed=0) == []

    def test_single_client_never_dropped(self):
        """When only one client is selected it always survives regardless of rate."""
        selected = [42]
        assert apply_stragglers(selected, 1.0, seed=0) == [42]
        assert apply_stragglers(selected, 0.9, seed=5) == [42]

    def test_rate_one_keeps_at_least_one(self):
        """Even with straggler_rate >= 1.0 at least one client survives."""
        selected = [1, 2, 3, 4, 5]
        result = apply_stragglers(selected, 1.0, seed=3)
        assert len(result) >= 1
        assert all((idx in selected for idx in result))

    def test_positive_selection_with_positive_rate_reduces_count(self):
        """With multiple clients and a positive straggler rate, count strictly decreases."""
        selected = list(range(10))
        result = apply_stragglers(selected, 0.3, seed=13)
        assert len(result) < len(selected)

    def test_different_seeds_drop_different_clients(self):
        """Different seeds cause different clients to be dropped (non-vacuous)."""
        selected = list(range(20))
        a = apply_stragglers(selected, 0.5, seed=10)
        b = apply_stragglers(selected, 0.5, seed=20)
        assert a != b

class TestAggregate:

    @pytest.fixture
    def basic_scenario(self):
        """Two clients with known weights and sample counts."""
        client_models = [np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([[3.0, 4.0], [5.0, 6.0]])]
        client_indices = [0, 1]
        client_data = [(np.zeros((30, 2)), np.zeros(30)), (np.zeros((70, 2)), np.zeros(70))]
        global_weights = np.zeros((2, 2))
        return (client_models, client_indices, client_data, global_weights)

    def test_weighted_average_computation(self, basic_scenario):
        """Result matches manual computation of sum_k (n_k/n_total)*w_k."""
        models, indices, data, gw = basic_scenario
        n0, n1 = (30, 70)
        expected = n0 / (n0 + n1) * models[0] + n1 / (n0 + n1) * models[1]
        result, _ = aggregate(models, indices, data, gw)
        assert np.allclose(result, expected)

    def test_sample_weighting_changes_result_vs_simple_average(self, basic_scenario):
        """Sample-weighted average differs from simple (unweighted) average when counts differ."""
        models, indices, data, gw = basic_scenario
        result, _ = aggregate(models, indices, data, gw)
        simple_avg = (models[0] + models[1]) / 2.0
        assert not np.allclose(result, simple_avg)

    def test_return_types_and_shapes(self, basic_scenario):
        """Return types are np.ndarray and shapes/dtypes are correct."""
        models, indices, data, gw = basic_scenario
        result, n_samples = aggregate(models, indices, data, gw)
        assert isinstance(result, np.ndarray)
        assert isinstance(n_samples, np.ndarray)
        assert result.dtype == np.float64
        assert n_samples.dtype == np.float64
        assert result.shape == (2, 2)
        assert n_samples.shape == (len(indices),)

    def test_client_n_samples_values(self, basic_scenario):
        """client_n_samples contains the correct per-client sample counts in order."""
        models, indices, data, gw = basic_scenario
        _, n_samples = aggregate(models, indices, data, gw)
        assert n_samples[0] == 30
        assert n_samples[1] == 70

    def test_empty_indices_returns_global_weights(self):
        """With empty client_indices the function returns global_weights unchanged."""
        gw = np.array([[5.0, 6.0], [7.0, 8.0]])
        result, n_samples = aggregate([], [], [], gw)
        assert np.array_equal(result, gw)
        assert len(n_samples) == 0

    def test_single_client_returns_that_model(self):
        """With one client the result equals that client's model."""
        model = np.array([[1.5, -2.5], [3.0, 4.5]])
        data = [(np.zeros((50, 2)), np.zeros(50))]
        gw = np.zeros((2, 2))
        result, n_samples = aggregate([model], [0], data, gw)
        assert np.allclose(result, model)
        assert n_samples[0] == 50

    def test_subset_of_clients_aggregated(self):
        """When client_indices lists a subset, only those models contribute."""
        models = [np.array([[1.0, 0.0]]), np.array([[0.0, 1.0]]), np.array([[1.0, 1.0]])]
        data = [(np.zeros((10, 2)), np.zeros(10)), (np.zeros((10, 2)), np.zeros(10)), (np.zeros((10, 2)), np.zeros(10))]
        indices = [0, 2]
        gw = np.zeros((1, 2))
        result, n_samples = aggregate(models, indices, data, gw)
        expected = (models[0] + models[1]) / 2.0
        assert np.allclose(result, expected)
        assert list(n_samples) == [10, 10]

    def test_unequal_sample_counts_weighting(self):
        """With very different sample counts the result is closer to the majority client (non-vacuous)."""
        models = [np.array([[100.0, 0.0]]), np.array([[0.0, 100.0]])]
        data = [(np.zeros((990, 2)), np.zeros(990)), (np.zeros((10, 2)), np.zeros(10))]
        indices = [0, 1]
        gw = np.zeros((1, 2))
        result, n_samples = aggregate(models, indices, data, gw)
        assert result[0, 0] > result[0, 1]
        assert np.allclose(n_samples, [990, 10])
