import pytest
import numpy as np
from academic_blueprint.evaluate import (
    run_experiment,
    run_with_tuning,
    aggregate_runs,
    TUNING_N_SEEDS,
    TUNING_SEED_OFFSET,
    INITIAL_WEIGHTS_SEED,
    INITIAL_WEIGHTS_SCALE,
)
from academic_blueprint.parameters import FEDPROX_MU_GRID, N_ROUNDS, N_CLASSES, N_CLIENTS


class TestConstants:
    """Tests for declared constants in evaluate module."""

    def test_tuning_n_seeds_is_positive_int(self):
        assert isinstance(TUNING_N_SEEDS, int)
        assert TUNING_N_SEEDS > 0

    def test_tuning_seed_offset_is_positive_int(self):
        assert isinstance(TUNING_SEED_OFFSET, int)
        assert TUNING_SEED_OFFSET > 0

    def test_initial_weights_seed_is_int(self):
        assert isinstance(INITIAL_WEIGHTS_SEED, int)

    def test_initial_weights_scale_is_positive_float(self):
        assert isinstance(INITIAL_WEIGHTS_SCALE, float)
        assert INITIAL_WEIGHTS_SCALE > 0.0


class TestRunExperiment:
    """Tests for run_experiment function."""

    def test_returns_dict_with_required_keys(self):
        """run_experiment returns a dict containing all expected keys."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        expected_keys = {
            'method', 'alpha', 'straggler_fraction', 'seed', 'mu',
            'final_test_accuracy', 'final_client_loss_variance', 'per_round_metrics',
        }
        assert isinstance(result, dict)
        assert expected_keys.issubset(result.keys())

    def test_input_params_preserved(self):
        """Input parameters are stored in the result dict."""
        result = run_experiment('fedprox', alpha=0.5, straggler_fraction=0.2, seed=123, mu=0.1)
        assert result['method'] == 'fedprox'
        assert result['alpha'] == 0.5
        assert result['straggler_fraction'] == 0.2
        assert result['seed'] == 123
        assert result['mu'] == 0.1

    def test_fedavg_mu_defaults_to_zero(self):
        """FedAvg uses mu=0.0 by default."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['mu'] == 0.0

    def test_final_test_accuracy_in_range(self):
        """final_test_accuracy is in [0, 1]."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert 0.0 <= result['final_test_accuracy'] <= 1.0

    def test_final_client_loss_variance_non_negative(self):
        """final_client_loss_variance is non-negative."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['final_client_loss_variance'] >= 0.0

    def test_per_round_metrics_length(self):
        """per_round_metrics has N_ROUNDS entries."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert len(result['per_round_metrics']) == N_ROUNDS

    def test_per_round_metrics_structure(self):
        """Each per-round metric dict has the expected keys and types."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        for i, metrics in enumerate(result['per_round_metrics']):
            assert 'round' in metrics
            assert 'test_accuracy' in metrics
            assert 'client_loss_variance' in metrics
            assert 'n_active_clients' in metrics
            assert metrics['round'] == i
            assert isinstance(metrics['round'], int)
            assert isinstance(metrics['test_accuracy'], float)
            assert isinstance(metrics['client_loss_variance'], float)
            assert isinstance(metrics['n_active_clients'], int)

    def test_per_round_accuracy_in_range(self):
        """Each round's test_accuracy is in [0, 1]."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        for metrics in result['per_round_metrics']:
            assert 0.0 <= metrics['test_accuracy'] <= 1.0

    def test_determinism(self):
        """Two calls with identical arguments produce identical results."""
        r1 = run_experiment('fedavg', alpha=0.5, straggler_fraction=0.2, seed=42)
        r2 = run_experiment('fedavg', alpha=0.5, straggler_fraction=0.2, seed=42)
        assert r1['final_test_accuracy'] == r2['final_test_accuracy']
        assert r1['final_client_loss_variance'] == r2['final_client_loss_variance']
        assert len(r1['per_round_metrics']) == len(r2['per_round_metrics'])
        for m1, m2 in zip(r1['per_round_metrics'], r2['per_round_metrics']):
            assert m1['test_accuracy'] == m2['test_accuracy']
            assert m1['client_loss_variance'] == m2['client_loss_variance']
            assert m1['n_active_clients'] == m2['n_active_clients']

    def test_fedprox_learns_nontrivially(self):
        """FedProx with reasonable mu achieves accuracy above random chance."""
        result = run_experiment('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42, mu=0.1)
        assert result['final_test_accuracy'] > 1.0 / N_CLASSES

    def test_fedavg_learns_nontrivially(self):
        """FedAvg achieves accuracy above random chance."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['final_test_accuracy'] > 1.0 / N_CLASSES

    def test_n_active_clients_positive(self):
        """n_active_clients is positive in each round."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.2, seed=42)
        for metrics in result['per_round_metrics']:
            assert metrics['n_active_clients'] >= 1

    def test_different_mu_produces_different_trajectory(self):
        """FedProx with different mu values produces different training results (non-vacuity)."""
        r_small = run_experiment('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42, mu=0.001)
        r_large = run_experiment('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42, mu=1.0)
        assert (
            r_small['final_test_accuracy'] != r_large['final_test_accuracy']
            or r_small['final_client_loss_variance'] != r_large['final_client_loss_variance']
        )

    def test_different_seeds_produce_different_results(self):
        """Different seeds produce different results (non-vacuity on seed parameter)."""
        r1 = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        r2 = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=123)
        assert (
            r1['final_test_accuracy'] != r2['final_test_accuracy']
            or r1['final_client_loss_variance'] != r2['final_client_loss_variance']
        )

    def test_straggler_fraction_affects_active_clients(self):
        """Higher straggler_fraction can reduce n_active_clients compared to zero straggler fraction."""
        r_no_straggler = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        r_high_straggler = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.4, seed=42)
        total_active_no = sum(m['n_active_clients'] for m in r_no_straggler['per_round_metrics'])
        total_active_high = sum(m['n_active_clients'] for m in r_high_straggler['per_round_metrics'])
        assert total_active_high <= total_active_no

    def test_final_metrics_match_last_round(self):
        """final_test_accuracy and final_client_loss_variance match the last per_round entry."""
        result = run_experiment('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        last = result['per_round_metrics'][-1]
        assert result['final_test_accuracy'] == last['test_accuracy']
        assert result['final_client_loss_variance'] == last['client_loss_variance']


class TestRunWithTuning:
    """Tests for run_with_tuning function."""

    def test_returns_dict_with_required_keys(self):
        """run_with_tuning returns a dict with all expected keys plus tuned_mu and tuning_results."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        expected_keys = {
            'method', 'alpha', 'straggler_fraction', 'seed', 'mu',
            'final_test_accuracy', 'final_client_loss_variance', 'per_round_metrics',
            'tuned_mu', 'tuning_results',
        }
        assert isinstance(result, dict)
        assert expected_keys.issubset(result.keys())

    def test_tuned_mu_from_grid(self):
        """The selected tuned_mu is a value from FEDPROX_MU_GRID."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['tuned_mu'] in FEDPROX_MU_GRID

    def test_fedavg_tuning_fixed_mu(self):
        """For FedAvg, mu is fixed at 0.0 and no tuning sweep is done."""
        result = run_with_tuning('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['mu'] == 0.0
        assert result['tuned_mu'] == 0.0

    def test_tuning_results_structure(self):
        """tuning_results is a list of dicts with 'mu' and 'mean_tuned_accuracy' keys."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        tuning_results = result['tuning_results']
        assert isinstance(tuning_results, list)
        assert len(tuning_results) == len(FEDPROX_MU_GRID)
        for entry in tuning_results:
            assert 'mu' in entry
            assert 'mean_tuned_accuracy' in entry
            assert entry['mu'] in FEDPROX_MU_GRID
            assert isinstance(entry['mean_tuned_accuracy'], float)
            assert 0.0 <= entry['mean_tuned_accuracy'] <= 1.0

    def test_tuning_results_mu_values_cover_grid(self):
        """tuning_results contains one entry per mu value in FEDPROX_MU_GRID."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        tuning_mus = [entry['mu'] for entry in result['tuning_results']]
        assert sorted(tuning_mus) == sorted(FEDPROX_MU_GRID)

    def test_fedavg_tuning_results_single_entry(self):
        """For FedAvg, tuning_results has a single entry with mu=0.0."""
        result = run_with_tuning('fedavg', alpha=1.0, straggler_fraction=0.0, seed=42)
        tuning_results = result['tuning_results']
        assert len(tuning_results) == 1
        assert tuning_results[0]['mu'] == 0.0

    def test_final_accuracy_in_range(self):
        """final_test_accuracy from tuning result is in [0, 1]."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert 0.0 <= result['final_test_accuracy'] <= 1.0

    def test_determinism(self):
        """Two calls with identical arguments produce identical results."""
        r1 = run_with_tuning('fedprox', alpha=0.5, straggler_fraction=0.0, seed=42)
        r2 = run_with_tuning('fedprox', alpha=0.5, straggler_fraction=0.0, seed=42)
        assert r1['final_test_accuracy'] == r2['final_test_accuracy']
        assert r1['tuned_mu'] == r2['tuned_mu']
        assert r1['final_client_loss_variance'] == r2['final_client_loss_variance']

    def test_fedprox_tunes_and_learns(self):
        """FedProx with tuning achieves accuracy above random chance (non-vacuity)."""
        result = run_with_tuning('fedprox', alpha=1.0, straggler_fraction=0.0, seed=42)
        assert result['final_test_accuracy'] > 1.0 / N_CLASSES

    def test_input_params_preserved(self):
        """Input parameters are stored correctly in the result dict."""
        result = run_with_tuning('fedprox', alpha=0.3, straggler_fraction=0.1, seed=99)
        assert result['method'] == 'fedprox'
        assert result['alpha'] == 0.3
        assert result['straggler_fraction'] == 0.1
        assert result['seed'] == 99


class TestAggregateRuns:
    """Tests for aggregate_runs function."""

    @staticmethod
    def _make_run_dict(method='fedavg', alpha=1.0, straggler_fraction=0.0,
                       accuracy=0.8, variance=0.5, mu=0.0, seed=42):
        """Helper to create a synthetic run result dict."""
        return {
            'method': method,
            'alpha': alpha,
            'straggler_fraction': straggler_fraction,
            'seed': seed,
            'mu': mu,
            'final_test_accuracy': accuracy,
            'final_client_loss_variance': variance,
            'per_round_metrics': [],
        }

    def test_empty_list_raises_valueerror(self):
        """aggregate_runs raises ValueError for an empty list."""
        with pytest.raises(ValueError):
            aggregate_runs([])

    def test_inconsistent_method_raises_valueerror(self):
        """aggregate_runs raises ValueError when methods differ."""
        runs = [self._make_run_dict(method='fedavg'), self._make_run_dict(method='fedprox')]
        with pytest.raises(ValueError):
            aggregate_runs(runs)

    def test_inconsistent_alpha_raises_valueerror(self):
        """aggregate_runs raises ValueError when alphas differ."""
        runs = [self._make_run_dict(alpha=0.1), self._make_run_dict(alpha=0.5)]
        with pytest.raises(ValueError):
            aggregate_runs(runs)

    def test_inconsistent_straggler_fraction_raises_valueerror(self):
        """aggregate_runs raises ValueError when straggler fractions differ."""
        runs = [
            self._make_run_dict(straggler_fraction=0.0),
            self._make_run_dict(straggler_fraction=0.2),
        ]
        with pytest.raises(ValueError):
            aggregate_runs(runs)

    def test_single_run_returns_correct_keys(self):
        """aggregate_runs returns all expected keys for a single run."""
        runs = [self._make_run_dict(accuracy=0.75, variance=0.3)]
        result = aggregate_runs(runs)
        expected_keys = {
            'method', 'alpha', 'straggler_fraction', 'mu',
            'test_accuracy_mean', 'test_accuracy_std_across_seeds',
            'client_loss_variance_mean', 'n_runs', 'test_accuracy_per_round',
        }
        assert isinstance(result, dict)
        assert expected_keys.issubset(result.keys())

    def test_single_run_std_is_zero(self):
        """With one run, test_accuracy_std_across_seeds is 0.0."""
        runs = [self._make_run_dict(accuracy=0.75)]
        result = aggregate_runs(runs)
        assert result['test_accuracy_std_across_seeds'] == 0.0

    def test_single_run_mean_equals_accuracy(self):
        """With one run, test_accuracy_mean equals that run's accuracy (non-vacuity)."""
        runs = [self._make_run_dict(accuracy=0.75)]
        result = aggregate_runs(runs)
        assert np.isclose(result['test_accuracy_mean'], 0.75)

    def test_multiple_runs_mean_computed_correctly(self):
        """test_accuracy_mean is the mean of accuracies."""
        accs = [0.7, 0.8, 0.9]
        runs = [self._make_run_dict(accuracy=a) for a in accs]
        result = aggregate_runs(runs)
        expected_mean = np.mean(accs)
        assert np.isclose(result['test_accuracy_mean'], expected_mean)

    def test_multiple_runs_std_computed_correctly(self):
        """test_accuracy_std_across_seeds is the sample standard deviation."""
        accs = [0.7, 0.8, 0.9]
        runs = [self._make_run_dict(accuracy=a) for a in accs]
        result = aggregate_runs(runs)
        expected_std = np.std(accs, ddof=1)
        assert np.isclose(result['test_accuracy_std_across_seeds'], expected_std)

    def test_client_loss_variance_mean_correct(self):
        """client_loss_variance_mean is the mean of variances."""
        vars_ = [0.3, 0.5, 0.7]
        runs = [self._make_run_dict(variance=v) for v in vars_]
        result = aggregate_runs(runs)
        expected = np.mean(vars_)
        assert np.isclose(result['client_loss_variance_mean'], expected)

    def test_n_runs_correct(self):
        """n_runs reflects the number of input dicts."""
        runs = [self._make_run_dict() for _ in range(5)]
        result = aggregate_runs(runs)
        assert result['n_runs'] == 5

    def test_method_alpha_straggler_preserved(self):
        """method, alpha, straggler_fraction are consistent and preserved."""
        runs = [
            self._make_run_dict(method='fedprox', alpha=0.5, straggler_fraction=0.2, mu=0.01),
            self._make_run_dict(method='fedprox', alpha=0.5, straggler_fraction=0.2, mu=0.02),
        ]
        result = aggregate_runs(runs)
        assert result['method'] == 'fedprox'
        assert result['alpha'] == 0.5
        assert result['straggler_fraction'] == 0.2

    def test_mu_is_mean_across_runs(self):
        """mu in aggregated result is the mean of per-run mu values."""
        runs = [self._make_run_dict(mu=0.01), self._make_run_dict(mu=0.02)]
        result = aggregate_runs(runs)
        assert np.isclose(result['mu'], 0.015)

    def test_two_runs_mean_differs_from_single_value(self):
        """Mean of two different accuracies equals their midpoint (non-vacuity)."""
        runs = [self._make_run_dict(accuracy=0.6), self._make_run_dict(accuracy=0.8)]
        result = aggregate_runs(runs)
        assert np.isclose(result['test_accuracy_mean'], 0.7)

    def test_two_runs_std_nonzero(self):
        """Std of two different accuracies is positive (non-vacuity)."""
        runs = [self._make_run_dict(accuracy=0.6), self._make_run_dict(accuracy=0.8)]
        result = aggregate_runs(runs)
        assert result['test_accuracy_std_across_seeds'] > 0.0
