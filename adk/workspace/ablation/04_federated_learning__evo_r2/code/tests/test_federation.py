import pytest
import numpy as np
from academic_blueprint.federation import ServerState, sample_clients, aggregate, apply_stragglers, DEFAULT_CLIENT_FRACTION, MAX_STRAGGLER_FRACTION

class TestServerStateReset:
    """Tests for ServerState.reset."""

    def test_reset_clears_history_and_sets_weights(self):
        state = ServerState()
        state.reset(np.zeros(5))
        assert state.round_history == []
        assert np.allclose(state.global_weights, np.zeros(5))

    def test_reset_copies_weights(self):
        state = ServerState()
        original = np.array([1.0, 2.0, 3.0])
        state.reset(original)
        original[0] = 99.0
        assert np.allclose(state.global_weights, np.array([1.0, 2.0, 3.0]))

    def test_reset_clears_previous_history(self):
        state = ServerState()
        state.reset(np.zeros(3))
        state.update(np.ones(3), {'test_accuracy': 0.5, 'client_loss_variance': 0.1, 'n_active_clients': 5})
        assert len(state.round_history) == 1
        state.reset(np.zeros(3))
        assert state.round_history == []
        assert np.allclose(state.global_weights, np.zeros(3))

class TestServerStateUpdate:
    """Tests for ServerState.update."""

    def test_update_stores_weights_and_appends_history(self):
        state = ServerState()
        state.reset(np.zeros(4))
        new_w = np.array([1.0, 2.0, 3.0, 4.0])
        metrics = {'test_accuracy': 0.8, 'client_loss_variance': 0.05, 'n_active_clients': 7}
        state.update(new_w, metrics)
        assert np.allclose(state.global_weights, new_w)
        assert len(state.round_history) == 1
        assert state.round_history[0] == metrics

    def test_update_before_reset_raises_runtime_error(self):
        state = ServerState()
        with pytest.raises(RuntimeError):
            state.update(np.ones(3), {'test_accuracy': 0.5, 'client_loss_variance': 0.1, 'n_active_clients': 5})

    def test_multiple_updates_accumulate_history(self):
        state = ServerState()
        state.reset(np.zeros(2))
        for i in range(5):
            w = np.array([float(i), float(i + 1)])
            m = {'test_accuracy': 0.5 + i * 0.01, 'client_loss_variance': 0.1 - i * 0.01, 'n_active_clients': 3}
            state.update(w, m)
        assert len(state.round_history) == 5
        assert np.allclose(state.global_weights, np.array([4.0, 5.0]))

    def test_update_copies_weights(self):
        state = ServerState()
        state.reset(np.zeros(3))
        new_w = np.array([1.0, 2.0, 3.0])
        state.update(new_w, {'test_accuracy': 0.5, 'client_loss_variance': 0.1, 'n_active_clients': 5})
        new_w[0] = 99.0
        assert state.global_weights[0] == 1.0

class TestSampleClients:
    """Tests for sample_clients."""

    def test_returns_correct_number_of_clients(self):
        rng = np.random.default_rng(42)
        result = sample_clients(10, 0.5, rng)
        assert len(result) == 5

    def test_returns_sorted_unique_ids_in_range(self):
        rng = np.random.default_rng(123)
        result = sample_clients(20, 0.3, rng)
        assert result == sorted(result)
        assert len(result) == len(set(result))
        assert all((0 <= cid < 20 for cid in result))

    def test_fraction_one_returns_all(self):
        rng = np.random.default_rng(0)
        result = sample_clients(10, 1.0, rng)
        assert result == list(range(10))

    def test_fraction_above_one_returns_all(self):
        rng = np.random.default_rng(0)
        result = sample_clients(7, 1.5, rng)
        assert result == list(range(7))

    def test_zero_clients_returns_empty(self):
        rng = np.random.default_rng(0)
        result = sample_clients(0, 0.5, rng)
        assert result == []

    def test_determinism_with_same_rng_state(self):
        rng1 = np.random.default_rng(99)
        rng2 = np.random.default_rng(99)
        r1 = sample_clients(15, 0.4, rng1)
        r2 = sample_clients(15, 0.4, rng2)
        assert r1 == r2

    def test_minimum_one_client_selected(self):
        rng = np.random.default_rng(7)
        result = sample_clients(10, 0.05, rng)
        assert len(result) >= 1

    def test_different_seeds_yield_different_selections(self):
        rng1 = np.random.default_rng(1)
        rng2 = np.random.default_rng(2)
        r1 = sample_clients(20, 0.5, rng1)
        r2 = sample_clients(20, 0.5, rng2)
        assert r1 != r2

class TestAggregate:
    """Tests for aggregate."""

    def test_weighted_average(self):
        updates = [np.array([1.0, 2.0]), np.array([3.0, 4.0])]
        sizes = [10, 30]
        gw = np.array([0.0, 0.0])
        result = aggregate(updates, sizes, gw)
        expected = np.array([2.5, 3.5])
        assert np.allclose(result, expected)

    def test_equal_sizes_gives_simple_average(self):
        updates = [np.array([2.0, 4.0]), np.array([4.0, 8.0])]
        sizes = [5, 5]
        gw = np.array([0.0, 0.0])
        result = aggregate(updates, sizes, gw)
        expected = np.array([3.0, 6.0])
        assert np.allclose(result, expected)

    def test_empty_updates_returns_global_weights(self):
        gw = np.array([1.0, 2.0, 3.0])
        result = aggregate([], [], gw)
        assert np.allclose(result, gw)

    def test_all_zero_sizes_falls_back_to_uniform(self):
        updates = [np.array([2.0, 4.0]), np.array([6.0, 8.0])]
        sizes = [0, 0]
        gw = np.array([0.0, 0.0])
        result = aggregate(updates, sizes, gw)
        expected = np.array([4.0, 6.0])
        assert np.allclose(result, expected)

    def test_single_update_returns_that_update(self):
        updates = [np.array([5.0, 10.0])]
        sizes = [7]
        gw = np.array([0.0, 0.0])
        result = aggregate(updates, sizes, gw)
        assert np.allclose(result, np.array([5.0, 10.0]))

    def test_result_dtype_matches_global_weights(self):
        updates = [np.array([1.0, 2.0], dtype=np.float64)]
        sizes = [3]
        gw = np.array([0.0, 0.0], dtype=np.float64)
        result = aggregate(updates, sizes, gw)
        assert result.dtype == np.float64

    def test_unequal_weights_not_simple_average(self):
        u1 = np.array([0.0])
        u2 = np.array([1.0])
        sizes = [1, 9]
        gw = np.array([0.0])
        result = aggregate([u1, u2], sizes, gw)
        assert result[0] > 0.5
        assert np.allclose(result, np.array([0.9]))

class TestApplyStragglers:
    """Tests for apply_stragglers."""

    def test_zero_fraction_returns_all(self):
        rng = np.random.default_rng(42)
        sampled = [0, 2, 4, 6, 8]
        result = apply_stragglers(sampled, 0.0, rng)
        assert result == sampled

    def test_correct_number_removed(self):
        rng = np.random.default_rng(10)
        sampled = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]
        result = apply_stragglers(sampled, 0.3, rng)
        n_removed = int(len(sampled) * 0.3)
        assert len(result) == len(sampled) - n_removed

    def test_returns_sorted_list(self):
        rng = np.random.default_rng(5)
        sampled = [5, 3, 9, 1, 7]
        result = apply_stragglers(sampled, 0.4, rng)
        assert result == sorted(result)

    def test_result_is_subset_of_input(self):
        rng = np.random.default_rng(77)
        sampled = [0, 3, 6, 9, 12, 15]
        result = apply_stragglers(sampled, 0.5, rng)
        assert set(result).issubset(set(sampled))

    def test_empty_input_returns_empty(self):
        rng = np.random.default_rng(0)
        result = apply_stragglers([], 0.5, rng)
        assert result == []

    def test_at_least_one_client_retained_when_all_would_be_removed(self):
        rng = np.random.default_rng(3)
        sampled = [0, 1]
        result = apply_stragglers(sampled, 1.0, rng)
        assert len(result) >= 1

    def test_determinism_with_same_rng_state(self):
        rng1 = np.random.default_rng(55)
        rng2 = np.random.default_rng(55)
        sampled = [0, 2, 4, 6, 8, 10]
        r1 = apply_stragglers(sampled, 0.4, rng1)
        r2 = apply_stragglers(sampled, 0.4, rng2)
        assert r1 == r2

    def test_stragglers_are_actually_removed_not_all_kept(self):
        rng = np.random.default_rng(123)
        sampled = list(range(20))
        result = apply_stragglers(sampled, 0.5, rng)
        assert len(result) < len(sampled)

class TestConstants:
    """Tests for module-level constants."""

    def test_default_client_fraction(self):
        assert isinstance(DEFAULT_CLIENT_FRACTION, float)
        assert 0 < DEFAULT_CLIENT_FRACTION <= 1.0

    def test_max_straggler_fraction(self):
        assert isinstance(MAX_STRAGGLER_FRACTION, float)
        assert 0 <= MAX_STRAGGLER_FRACTION <= 1.0
