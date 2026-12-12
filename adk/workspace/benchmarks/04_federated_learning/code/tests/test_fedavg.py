import numpy as np
import pytest
from academic_blueprint import N_FEATURES, N_CLASSES, ROUNDS, N_CLIENTS, SEEDS, DIRICHLET_ALPHAS, STRAGGLER_PROBS
from fedavg import run_fedavg

def _make_client(n_samples: int=50) -> dict:
    """Create a synthetic client data dict with the correct shape and dtype."""
    rng = np.random.default_rng(42)
    X = rng.standard_normal((n_samples, N_FEATURES)).astype(np.float64)
    y = rng.integers(0, N_CLASSES, size=n_samples).astype(np.int64)
    return {'X': X, 'y': y}

def _make_client_data(n_clients: int=N_CLIENTS) -> list:
    """Create a list of synthetic client data dicts."""
    return [_make_client() for _ in range(n_clients)]

class TestRunFedavgReturnStructure:
    """Tests that run_fedavg returns the correct dict structure and types."""

    def test_returns_dict_with_exact_keys(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert isinstance(result, dict)
        expected_keys = {'rounds', 'final_loss', 'mean_gradient_norm', 'weight_variances'}
        assert set(result.keys()) == expected_keys

    def test_rounds_is_list_of_correct_length(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert isinstance(result['rounds'], list)
        assert len(result['rounds']) == ROUNDS

    def test_rounds_elements_are_floats(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        for val in result['rounds']:
            assert isinstance(val, float)

    def test_final_loss_is_float(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert isinstance(result['final_loss'], float)

    def test_final_loss_equals_last_round(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert result['final_loss'] == result['rounds'][-1]

    def test_mean_gradient_norm_is_non_negative(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert isinstance(result['mean_gradient_norm'], float)
        assert result['mean_gradient_norm'] >= 0.0

    def test_weight_variances_is_list_of_correct_length(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert isinstance(result['weight_variances'], list)
        assert len(result['weight_variances']) == ROUNDS

    def test_weight_variances_elements_are_floats(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        for val in result['weight_variances']:
            assert isinstance(val, float)

    def test_weight_variances_first_element_is_zero(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert result['weight_variances'][0] == 0.0

    def test_weight_variances_are_non_negative(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        for val in result['weight_variances']:
            assert val >= 0.0

class TestRunFedavgDeterminism:
    """Tests that run_fedavg is deterministic for identical inputs."""

    def test_same_args_produce_identical_output(self):
        client_data = _make_client_data()
        result1 = run_fedavg(client_data, straggler_prob=0.3, seed=SEEDS[0])
        result2 = run_fedavg(client_data, straggler_prob=0.3, seed=SEEDS[0])
        assert result1['rounds'] == result2['rounds']
        assert result1['final_loss'] == result2['final_loss']
        assert result1['mean_gradient_norm'] == result2['mean_gradient_norm']
        assert result1['weight_variances'] == result2['weight_variances']

    def test_different_seeds_may_produce_different_output(self):
        client_data = _make_client_data()
        if len(SEEDS) < 2:
            pytest.skip('Need at least 2 seeds to test difference')
        result1 = run_fedavg(client_data, straggler_prob=0.3, seed=SEEDS[0])
        result2 = run_fedavg(client_data, straggler_prob=0.3, seed=SEEDS[1])
        assert isinstance(result2['rounds'], list)
        assert len(result2['rounds']) == ROUNDS

class TestRunFedavgEdgeCases:
    """Tests edge cases described in the interface docstring."""

    def test_empty_client_data_returns_degenerate_result(self):
        result = run_fedavg([], straggler_prob=0.0, seed=0)
        assert result['rounds'] == [float('inf')] * ROUNDS
        assert result['final_loss'] == float('inf')
        assert result['mean_gradient_norm'] == 0.0
        assert result['weight_variances'] == [0.0] * ROUNDS

    def test_straggler_prob_1_returns_degenerate_result(self) -> None:
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=1.0, seed=0)
        assert result['rounds'] == [float('inf')] * ROUNDS
        assert result['final_loss'] == float('inf')
        assert result['mean_gradient_norm'] >= 0.0
        assert len(result['weight_variances']) == ROUNDS
        assert result['weight_variances'][0] == 0.0

    def test_rounds_ordered_by_index(self):
        client_data = _make_client_data()
        result = run_fedavg(client_data, straggler_prob=0.0, seed=0)
        assert result['final_loss'] == result['rounds'][-1]

class TestRunFedavgLearningBehaviour:
    """Tests that the algorithm actually learns (loss decreases)."""

    def test_loss_decreases_over_rounds(self):
        """With no stragglers and enough data, loss should generally decrease."""
        client_data = _make_client_data(n_clients=10)
        result = run_fedavg(client_data, straggler_prob=0.0, seed=SEEDS[0])
        assert result['rounds'][0] != float('inf')
        assert result['rounds'][-1] <= result['rounds'][0] + 1e-06

    def test_nonzero_weight_variance_with_participants(self):
        """With participating clients, weight variances after round 0 should be > 0."""
        client_data = _make_client_data(n_clients=5)
        result = run_fedavg(client_data, straggler_prob=0.0, seed=SEEDS[0])
        any_nonzero = any((v > 0.0 for v in result['weight_variances'][1:]))
        assert any_nonzero

    def test_gradient_norm_positive_with_participants(self):
        """With participating clients, mean_gradient_norm should be > 0."""
        client_data = _make_client_data(n_clients=5)
        result = run_fedavg(client_data, straggler_prob=0.0, seed=SEEDS[0])
        assert result['mean_gradient_norm'] > 0.0
