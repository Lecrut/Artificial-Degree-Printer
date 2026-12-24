import numpy as np
import pytest
from method_adaptive_fedprox import compute_client_drift, adapt_mu, train_adaptive_fedprox
from data import generate_synthetic_data
from parameters import N_CLASSES, N_FEATURES, N_SAMPLES_PER_CLIENT, DRIFT_THRESHOLD, MU_ADAPT_RATE, LEARNING_RATE, BATCH_SIZE, FRACTION_PARTICIPATION

WEIGHT_SIZE = N_FEATURES * N_CLASSES + N_CLASSES
MAX_MU = 2.0


class TestComputeClientDrift:

    def test_identical_weights_return_zero(self):
        weights = list(np.arange(WEIGHT_SIZE, dtype=float))
        result = compute_client_drift(weights, weights)
        assert result == 0.0

    def test_different_weights_return_positive(self):
        local = [1.0] * WEIGHT_SIZE
        glob = [0.5] * WEIGHT_SIZE
        result = compute_client_drift(local, glob)
        assert isinstance(result, float)
        assert result > 0.0

    def test_known_l2_distance(self):
        local = [3.0, 4.0, 0.0, 0.0]
        glob = [6.0, 8.0, 0.0, 0.0]
        result = compute_client_drift(local, glob)
        expected = np.linalg.norm(np.array(local) - np.array(glob))
        assert np.isclose(result, expected)

    def test_zero_global_weights_return_norm_of_local(self):
        local = [1.0, 2.0, 3.0]
        glob = [0.0, 0.0, 0.0]
        result = compute_client_drift(local, glob)
        expected = np.linalg.norm(np.array(local) - np.array(glob))
        assert np.isclose(result, expected)

    def test_result_is_non_negative_float(self):
        local = [1.0] + [0.0] * (WEIGHT_SIZE - 1)
        glob = [0.5] + [0.0] * (WEIGHT_SIZE - 1)
        result = compute_client_drift(local, glob)
        assert isinstance(result, float)
        assert result >= 0.0


class TestAdaptMu:

    def test_drift_above_threshold_increases_mu(self):
        new_mu = adapt_mu(0.3, DRIFT_THRESHOLD + 10.0, DRIFT_THRESHOLD, 0.5, 0.3, MAX_MU)
        assert new_mu > 0.3

    def test_drift_below_threshold_decreases_mu(self):
        new_mu = adapt_mu(0.7, 0.001, DRIFT_THRESHOLD, 0.5, 0.7, MAX_MU)
        assert new_mu < 0.7

    def test_drift_equal_threshold_keeps_mu_unchanged(self):
        new_mu = adapt_mu(0.5, DRIFT_THRESHOLD, DRIFT_THRESHOLD, 0.5, 0.5, MAX_MU)
        assert np.isclose(new_mu, 0.5)

    def test_drift_above_threshold_known_value(self):
        drift = DRIFT_THRESHOLD + 0.5
        result = adapt_mu(0.4, drift, DRIFT_THRESHOLD, 0.5, 0.4, MAX_MU)
        delta = 0.5 * (drift - DRIFT_THRESHOLD)
        expected = max(0.0, min(0.4 + delta, MAX_MU))
        assert np.isclose(result, expected)

    def test_drift_below_threshold_known_value(self):
        drift = 0.0
        result = adapt_mu(1.0, drift, DRIFT_THRESHOLD, 0.5, 1.0, MAX_MU)
        delta = 0.5 * (drift - DRIFT_THRESHOLD)
        expected = max(0.0, min(1.0 + delta, MAX_MU))
        assert np.isclose(result, expected)

    def test_result_clamped_at_zero(self):
        result = adapt_mu(0.01, 0.0, DRIFT_THRESHOLD, 1.0, 0.01, MAX_MU)
        assert result >= 0.0
        expected = max(0.0, min(0.01 + 1.0 * (0.0 - DRIFT_THRESHOLD), MAX_MU))
        assert np.isclose(result, expected)

    def test_result_clamped_at_max_mu(self):
        result = adapt_mu(1.5, DRIFT_THRESHOLD + 10.0, DRIFT_THRESHOLD, 5.0, 1.5, MAX_MU)
        assert result <= MAX_MU
        expected = max(0.0, min(1.5 + 5.0 * (DRIFT_THRESHOLD + 10.0 - DRIFT_THRESHOLD), MAX_MU))
        assert np.isclose(result, expected)

    def test_result_in_valid_range(self):
        for mu in [0.0, 0.25, 0.5, 0.75, 1.0]:
            for drift in [0.0, DRIFT_THRESHOLD, DRIFT_THRESHOLD * 5]:
                result = adapt_mu(mu, drift, DRIFT_THRESHOLD, 0.3, mu, MAX_MU)
                assert 0.0 <= result <= MAX_MU

    def test_fixed_point_at_mu_init_when_drift_equals_threshold(self):
        mu_init = 0.5
        for mu in [0.2, 0.5, 0.8, 1.0]:
            result = adapt_mu(mu, DRIFT_THRESHOLD, DRIFT_THRESHOLD, MU_ADAPT_RATE, mu_init, MAX_MU)
            assert np.isclose(result, mu)

    def test_additive_rule_with_zero_rate(self):
        result = adapt_mu(0.4, DRIFT_THRESHOLD + 2.0, DRIFT_THRESHOLD, 0.0, 0.4, MAX_MU)
        assert np.isclose(result, 0.4)


class TestTrainAdaptiveFedprox:

    @pytest.fixture()
    def small_data(self):
        return generate_synthetic_data(
            n_clients=3,
            n_classes=N_CLASSES,
            n_features=N_FEATURES,
            n_samples_per_client=N_SAMPLES_PER_CLIENT,
            alpha=0.5,
            seed=42,
        )

    def _call(self, data, seed=0, rounds=2):
        rng = np.random.default_rng(seed)
        return train_adaptive_fedprox(
            data,
            n_clients=3,
            rounds=rounds,
            lr=LEARNING_RATE,
            local_epochs=1,
            batch_size=BATCH_SIZE,
            fraction=FRACTION_PARTICIPATION,
            mu_init=0.01,
            threshold=DRIFT_THRESHOLD,
            adapt_rate=MU_ADAPT_RATE,
            max_mu=MAX_MU,
            straggler_rate=0.2,
            rng=rng,
        )

    def test_returns_dict_with_required_keys(self, small_data):
        result = self._call(small_data)
        assert isinstance(result, dict)
        for key in ('rounds', 'mu', 'drift', 'round_accuracies', 'global_weights'):
            assert key in result

    def test_list_lengths_match_rounds(self, small_data):
        rounds = 2
        result = self._call(small_data, rounds=rounds)
        assert len(result['rounds']) == rounds
        assert len(result['mu']) == rounds
        assert len(result['drift']) == rounds
        assert len(result['round_accuracies']) == rounds

    def test_round_indices_correct(self, small_data):
        rounds = 2
        result = self._call(small_data, rounds=rounds)
        assert result['rounds'] == list(range(rounds))

    def test_global_weights_length(self, small_data):
        result = self._call(small_data)
        assert 'global_weights' in result
        assert len(result['global_weights']) == WEIGHT_SIZE

    def test_accuracy_values_in_valid_range(self, small_data):
        result = self._call(small_data)
        for acc in result['round_accuracies']:
            assert 0.0 <= acc <= 1.0

    def test_drift_values_non_negative(self, small_data):
        result = self._call(small_data)
        for d in result['drift']:
            assert d >= 0.0

    def test_mu_values_in_valid_range(self, small_data):
        result = self._call(small_data)
        for mu in result['mu']:
            assert 0.0 <= mu <= MAX_MU

    def test_mu_starts_at_mu_init(self, small_data):
        mu_init = 0.42
        rng = np.random.default_rng(0)
        result = train_adaptive_fedprox(
            small_data,
            n_clients=3,
            rounds=3,
            lr=LEARNING_RATE,
            local_epochs=1,
            batch_size=BATCH_SIZE,
            fraction=FRACTION_PARTICIPATION,
            mu_init=mu_init,
            threshold=DRIFT_THRESHOLD,
            adapt_rate=MU_ADAPT_RATE,
            max_mu=MAX_MU,
            straggler_rate=0.2,
            rng=rng,
        )
        assert np.isclose(result['mu'][0], mu_init)

    def test_mu_changes_when_drift_differs_from_threshold(self, small_data):
        result = self._call(small_data, rounds=4)
        assert len(set(result['mu'])) > 1

    def test_determinism_same_rng_produces_identical_results(self, small_data):
        result1 = self._call(small_data, seed=123)
        result2 = self._call(small_data, seed=123)
        assert result1['rounds'] == result2['rounds']
        assert result1['round_accuracies'] == result2['round_accuracies']
        assert result1['mu'] == result2['mu']
        assert 'global_weights' in result1
        assert 'global_weights' in result2
        assert np.allclose(result1['global_weights'], result2['global_weights'])

    def test_training_produces_nonzero_accuracies(self, small_data):
        result = self._call(small_data, rounds=3)
        assert max(result['round_accuracies']) > 0.0

    def test_weights_change_after_training(self, small_data):
        result = self._call(small_data)
        assert 'global_weights' in result
        weights = result['global_weights']
        assert len(weights) == WEIGHT_SIZE
        assert not all(w == 0.0 for w in weights)

    def test_global_weights_is_list_of_floats(self, small_data):
        result = self._call(small_data)
        assert isinstance(result['global_weights'], list)
        for w in result['global_weights']:
            assert isinstance(w, (int, float))
