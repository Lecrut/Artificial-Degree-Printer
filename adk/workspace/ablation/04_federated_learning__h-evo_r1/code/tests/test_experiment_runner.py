"""Unit tests for experiment_runner module."""
import numpy as np
import pytest
from unittest.mock import patch, MagicMock
from parameters import N_ROUNDS, N_REPETITIONS, SEEDS, DIRICHLET_LEVELS, DROPOUT_RATES, FIXED_MU_VALUES, ADAPTIVE_SENSITIVITY, METHODS, N_FEATURES, N_CLASSES, N_CLIENTS, SAMPLES_PER_CLASS
from experiment_runner import run_single_experiment, run_all_experiments
from federated import federated_round as real_federated_round
from adaptive_fedprox import adaptive_round as real_adaptive_round
from data_generator import generate_dataset, partition_dirichlet

def _mock_federated_round(w_global, b_global, client_datasets, test_data, method, mu, n_epochs, batch_size, lr, client_fraction, dropout_rate, seed):
    """Lightweight mock for federated_round (12 params). Returns immediately."""
    rng = np.random.RandomState(seed % 2 ** 31)
    accuracy = float(rng.uniform(0.1, 0.9))
    variance = float(rng.uniform(0.0, 1.0))
    n_sel = int(max(1, int(N_CLIENTS * client_fraction)))
    n_part = min(n_sel, N_CLIENTS)
    client_accuracies = [float(rng.uniform(0.0, 1.0)) for _ in range(N_CLIENTS)]
    client_losses = [float(rng.uniform(0.0, 2.0)) for _ in range(N_CLIENTS)]
    client_weights = [{'W': rng.randn(N_FEATURES, N_CLASSES), 'b': rng.randn(N_CLASSES)} for _ in range(N_CLIENTS)]
    return {'w_global': rng.randn(N_FEATURES, N_CLASSES), 'b_global': rng.randn(N_CLASSES), 'test_accuracy': accuracy, 'loss_variance': variance, 'client_accuracies': client_accuracies, 'client_losses': client_losses, 'client_weights': client_weights, 'n_participating': n_part, 'n_selected': n_sel}

def _mock_adaptive_round(w_global, b_global, client_datasets, test_data, n_epochs, batch_size, lr, sensitivity, client_fraction, dropout_rate, seed):
    """Lightweight mock for adaptive_round (11 params). Returns immediately."""
    rng = np.random.RandomState(seed % 2 ** 31)
    accuracy = float(rng.uniform(0.1, 0.9))
    variance = float(rng.uniform(0.0, 1.0))
    n_sel = int(max(1, int(N_CLIENTS * client_fraction)))
    n_part = min(n_sel, N_CLIENTS)
    client_accuracies = [float(rng.uniform(0.0, 1.0)) for _ in range(N_CLIENTS)]
    client_losses = [float(rng.uniform(0.0, 2.0)) for _ in range(N_CLIENTS)]
    client_weights = [{'W': rng.randn(N_FEATURES, N_CLASSES), 'b': rng.randn(N_CLASSES)} for _ in range(N_CLIENTS)]
    return {'w_global': rng.randn(N_FEATURES, N_CLASSES), 'b_global': rng.randn(N_CLASSES), 'test_accuracy': accuracy, 'loss_variance': variance, 'client_accuracies': client_accuracies, 'client_losses': client_losses, 'client_weights': client_weights, 'n_participating': n_part, 'n_selected': n_sel, 'adaptive_mu': float(rng.uniform(0.001, 0.5))}

def _mocks():
    """Return a tuple of context managers patching both round functions."""
    p1 = patch('experiment_runner.federated_round', _mock_federated_round)
    p2 = patch('experiment_runner.adaptive_round', _mock_adaptive_round)
    return (p1, p2)

class TestRunSingleExperiment:
    """Tests for run_single_experiment."""

    def test_returns_dict_with_all_required_keys(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        required_keys = {'method', 'alpha', 'seed', 'mu', 'dropout_rate', 'rounds', 'final_accuracy', 'mean_loss_variance'}
        assert isinstance(result, dict)
        assert required_keys.issubset(result.keys())

    def test_method_field_matches_input(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                for method in METHODS:
                    mu = 0.0 if method != 'fedprox_fixed' else 0.01
                    result = run_single_experiment(method, 0.5, 42, mu=mu)
                    assert result['method'] == method

    def test_alpha_field_matches_input(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                alpha = 0.1
                result = run_single_experiment('fedavg', alpha, 42)
        assert result['alpha'] == alpha

    def test_seed_field_matches_input(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                seed = 123
                result = run_single_experiment('fedavg', 0.5, seed)
        assert result['seed'] == seed

    def test_dropout_rate_field_matches_input(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                dr = 0.2
                result = run_single_experiment('fedavg', 0.5, 42, dropout_rate=dr)
        assert result['dropout_rate'] == dr

    def test_mu_is_zero_for_fedavg(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42, mu=0.99)
        assert result['mu'] == 0.0

    def test_mu_passed_through_for_fedprox_fixed(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                mu_val = 0.05
                result = run_single_experiment('fedprox_fixed', 0.5, 42, mu=mu_val)
        assert result['mu'] == mu_val

    def test_mu_is_adaptive_sensitivity_for_adaptive(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('adaptive_fedprox', 0.5, 42, mu=0.99)
        assert result['mu'] == ADAPTIVE_SENSITIVITY

    def test_rounds_is_list_of_correct_length(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        assert isinstance(result['rounds'], list)
        assert len(result['rounds']) == N_ROUNDS

    def test_rounds_have_required_keys(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        for r in result['rounds']:
            assert 'round' in r
            assert 'test_accuracy' in r
            assert 'loss_variance' in r

    def test_rounds_are_zero_indexed_and_sequential(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        for i, r in enumerate(result['rounds']):
            assert r['round'] == i

    def test_test_accuracy_in_valid_range_with_mock(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        for r in result['rounds']:
            acc = r['test_accuracy']
            assert 0.0 <= acc <= 1.0

    def test_real_federated_round_contract_accuracy_in_valid_range(self):
        """Contract test: real federated_round returns test_accuracy in [0, 1].

        Unlike mock tests, this validates the actual implementation's output range.
        """
        n_samples = SAMPLES_PER_CLASS * N_CLASSES
        X_train, X_test, y_train, y_test = generate_dataset(n_samples, N_FEATURES, N_CLASSES, seed=1)
        client_datasets = partition_dirichlet(X_train, y_train, N_CLIENTS, 0.5, seed=1)
        test_data = (X_test, y_test)
        w_global = np.zeros((N_FEATURES, N_CLASSES))
        b_global = np.zeros(N_CLASSES)
        result = real_federated_round(w_global, b_global, client_datasets, test_data, 'fedavg', 0.0, 1, 32, 0.01, 1.0, 0.0, seed=42)
        acc = result['test_accuracy']
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0, f'Real federated_round test_accuracy={acc} outside [0, 1]'

    def test_real_adaptive_round_contract_accuracy_in_valid_range(self):
        """Contract test: real adaptive_round returns test_accuracy in [0, 1].

        Unlike mock tests, this validates the actual implementation's output range.
        """
        n_samples = SAMPLES_PER_CLASS * N_CLASSES
        X_train, X_test, y_train, y_test = generate_dataset(n_samples, N_FEATURES, N_CLASSES, seed=1)
        client_datasets = partition_dirichlet(X_train, y_train, N_CLIENTS, 0.5, seed=1)
        test_data = (X_test, y_test)
        w_global = np.zeros((N_FEATURES, N_CLASSES))
        b_global = np.zeros(N_CLASSES)
        result = real_adaptive_round(w_global, b_global, client_datasets, test_data, 1, 32, 0.01, ADAPTIVE_SENSITIVITY, 1.0, 0.0, seed=42)
        acc = result['test_accuracy']
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0, f'Real adaptive_round test_accuracy={acc} outside [0, 1]'

    def test_loss_variance_non_negative(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        for r in result['rounds']:
            assert r['loss_variance'] >= 0.0

    def test_final_accuracy_matches_last_round(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        last_acc = result['rounds'][-1]['test_accuracy']
        assert result['final_accuracy'] == last_acc

    def test_mean_loss_variance_is_arithmetic_mean(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                result = run_single_experiment('fedavg', 0.5, 42)
        variances = [r['loss_variance'] for r in result['rounds']]
        expected_mean = sum(variances) / len(variances)
        assert np.isclose(result['mean_loss_variance'], expected_mean)

    def test_determinism_same_args_same_result(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                r1 = run_single_experiment('fedavg', 0.5, 42, mu=0.01, dropout_rate=0.1)
                r2 = run_single_experiment('fedavg', 0.5, 42, mu=0.01, dropout_rate=0.1)
        assert r1['final_accuracy'] == r2['final_accuracy']
        assert r1['mean_loss_variance'] == r2['mean_loss_variance']
        assert len(r1['rounds']) == len(r2['rounds'])
        for a, b in zip(r1['rounds'], r2['rounds']):
            assert a['test_accuracy'] == b['test_accuracy']
            assert a['loss_variance'] == b['loss_variance']

    def test_reproducibility_same_seed_gives_identical_rounds(self):
        """Primary contract: same seed must produce identical results (determinism)."""
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = []
                for _ in range(3):
                    r = run_single_experiment('fedavg', 0.3, 77, mu=0.02, dropout_rate=0.15)
                    results.append(r)
        for other in results[1:]:
            assert results[0]['final_accuracy'] == other['final_accuracy']
            assert results[0]['mean_loss_variance'] == other['mean_loss_variance']
            assert len(results[0]['rounds']) == len(other['rounds'])
            for a, b in zip(results[0]['rounds'], other['rounds']):
                assert a['test_accuracy'] == b['test_accuracy']
                assert a['loss_variance'] == b['loss_variance']

    def test_different_seed_different_result(self):
        """Two calls with different seeds produce different internal round randomness.

        This is a weaker property tested with the mock; the primary contract is
        reproducibility (same seed -> same result) tested above.
        """
        p1, p2 = _mocks()
        with p1:
            with p2:
                r1 = run_single_experiment('fedavg', 0.5, 1)
                r2 = run_single_experiment('fedavg', 0.5, 9999)
        assert r1['rounds'][0]['loss_variance'] != r2['rounds'][0]['loss_variance'] or r1['rounds'][0]['test_accuracy'] != r2['rounds'][0]['test_accuracy']

    def test_works_for_all_methods(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                for method in METHODS:
                    mu = 0.01 if method == 'fedprox_fixed' else 0.0
                    result = run_single_experiment(method, 0.5, 42, mu=mu, dropout_rate=0.1)
                    assert result['method'] == method
                    assert len(result['rounds']) == N_ROUNDS
                    assert 0.0 <= result['final_accuracy'] <= 1.0

    def test_works_for_all_alpha_values(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                for alpha in DIRICHLET_LEVELS:
                    result = run_single_experiment('fedavg', alpha, 42)
                    assert result['alpha'] == alpha

    def test_works_for_all_dropout_rates(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                for dr in DROPOUT_RATES:
                    result = run_single_experiment('fedavg', 0.5, 42, dropout_rate=dr)
                    assert result['dropout_rate'] == dr

class TestRunAllExperiments:
    """Tests for run_all_experiments."""

    def test_returns_list_of_dicts(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        assert isinstance(results, list)
        for r in results:
            assert isinstance(r, dict)

    def test_expected_total_length(self):
        """Verify the total grid size and per-triple iteration structure.

        For each (method, alpha, dropout_rate) triple:
          - fedprox_fixed contributes len(FIXED_MU_VALUES) * N_REPETITIONS runs
          - other methods contribute 1 * N_REPETITIONS runs
        Additionally, verify per-triple counts and correct mu per method to
        confirm iteration structure beyond mere cardinality.
        """
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        expected_total = 0
        for method in METHODS:
            n_mu = len(FIXED_MU_VALUES) if method == 'fedprox_fixed' else 1
            for alpha in DIRICHLET_LEVELS:
                for dr in DROPOUT_RATES:
                    expected_total += n_mu * N_REPETITIONS
        assert len(results) == expected_total
        for method in METHODS:
            for alpha in DIRICHLET_LEVELS:
                for dr in DROPOUT_RATES:
                    triple_results = [r for r in results if r['method'] == method and np.isclose(r['alpha'], alpha) and np.isclose(r['dropout_rate'], dr)]
                    if method == 'fedprox_fixed':
                        assert len(triple_results) == N_REPETITIONS * len(FIXED_MU_VALUES)
                        mu_seen = {r['mu'] for r in triple_results}
                        assert mu_seen == set(FIXED_MU_VALUES)
                    elif method == 'adaptive_fedprox':
                        assert len(triple_results) == N_REPETITIONS
                        assert all((np.isclose(r['mu'], ADAPTIVE_SENSITIVITY) for r in triple_results))
                    else:
                        assert len(triple_results) == N_REPETITIONS
                        assert all((np.isclose(r['mu'], 0.0) for r in triple_results))

    def test_each_result_has_required_keys(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        required_keys = {'method', 'alpha', 'seed', 'mu', 'dropout_rate', 'rounds', 'final_accuracy', 'mean_loss_variance'}
        for r in results:
            assert required_keys.issubset(r.keys())

    def test_methods_covered(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        methods_in_results = {r['method'] for r in results}
        assert methods_in_results == set(METHODS)

    def test_alpha_values_covered(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        alphas_in_results = {r['alpha'] for r in results}
        assert alphas_in_results == set(DIRICHLET_LEVELS)

    def test_dropout_rates_covered(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        dropout_in_results = {r['dropout_rate'] for r in results}
        assert dropout_in_results == set(DROPOUT_RATES)

    def test_all_seeds_present(self):
        """Verify seeds are correctly cycled through the SEEDS list.

        The seed-selection logic uses index = repetition_index mod len(SEEDS),
        so the expected number of distinct seeds is min(N_REPETITIONS, len(SEEDS)),
        and all seeds must come from the SEEDS list.
        """
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        seeds_in_results = {r['seed'] for r in results}
        assert seeds_in_results.issubset(set(SEEDS))
        expected_distinct = min(N_REPETITIONS, len(SEEDS))
        assert len(seeds_in_results) == expected_distinct

    def test_fedprox_fixed_has_multiple_mu_values(self):
        """Verify mu values for fedprox_fixed and correct mu for other methods.

        - fedprox_fixed results carry exactly the values from FIXED_MU_VALUES.
        - fedavg results always have mu == 0.0.
        - adaptive_fedprox results always have mu == ADAPTIVE_SENSITIVITY.
        """
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        fedprox_results = [r for r in results if r['method'] == 'fedprox_fixed']
        assert len(fedprox_results) > 0, 'Expected fedprox_fixed results to exist'
        mu_values = {r['mu'] for r in fedprox_results}
        assert mu_values == set(FIXED_MU_VALUES)
        fedavg_results = [r for r in results if r['method'] == 'fedavg']
        assert len(fedavg_results) > 0, 'Expected fedavg results to exist'
        for r in fedavg_results:
            assert r['mu'] == 0.0
        adaptive_results = [r for r in results if r['method'] == 'adaptive_fedprox']
        assert len(adaptive_results) > 0, 'Expected adaptive_fedprox results to exist'
        for r in adaptive_results:
            assert r['mu'] == ADAPTIVE_SENSITIVITY
        fixed_mu_set = set(FIXED_MU_VALUES)
        for r in results:
            if r['method'] == 'fedavg':
                assert r['mu'] not in fixed_mu_set or r['mu'] == 0.0
            elif r['method'] == 'adaptive_fedprox':
                assert r['mu'] not in fixed_mu_set or r['mu'] == ADAPTIVE_SENSITIVITY

    def test_fedavg_mu_always_zero(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        for r in results:
            if r['method'] == 'fedavg':
                assert r['mu'] == 0.0

    def test_adaptive_fedprox_mu_always_sensitivity(self):
        p1, p2 = _mocks()
        with p1:
            with p2:
                results = run_all_experiments()
        for r in results:
            if r['method'] == 'adaptive_fedprox':
                assert r['mu'] == ADAPTIVE_SENSITIVITY
