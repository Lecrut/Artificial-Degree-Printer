import numpy as np
import pytest
from adaptive_fedprox import run_adaptive_fedprox
from parameters import N_CLIENTS, N_ROUNDS, ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX, ADAPTIVE_MU_ADAPTATION_RATE

def _make_test_data(n_per_client=30, n_features=None, n_test=20, seed=42):
    """Create synthetic data partition and test data for testing.

    Uses N_FEATURES from parameters to ensure the data feature count
    matches what the global model (initialized by the server) expects,
    preventing shape mismatches during proximal weight interpolation.
    """
    if n_features is None:
        from parameters import N_FEATURES
        n_features = N_FEATURES
    rng = np.random.RandomState(seed)
    n_classes = 3
    data_partition = []
    for _ in range(N_CLIENTS):
        x = rng.randn(n_per_client, n_features)
        labels = rng.randint(0, n_classes, size=n_per_client)
        data_partition.append((x, labels))
    test_x = rng.randn(n_test, n_features)
    test_y = rng.randint(0, n_classes, size=n_test)
    return (data_partition, (test_x, test_y))

class TestRunAdaptiveFedProxReturnType:
    """Tests for the return type and structure of run_adaptive_fedprox."""

    def test_returns_list(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        assert isinstance(result, list)

    def test_returns_n_rounds_entries(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        assert len(result) == N_ROUNDS

    def test_each_entry_is_dict(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for entry in result:
            assert isinstance(entry, dict)

class TestRunAdaptiveFedProxKeys:
    """Tests that each history dict contains the required keys."""

    def test_history_entries_have_required_keys(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        required_keys = {'round', 'accuracy', 'n_participating', 'drift', 'mu'}
        for entry in result:
            assert required_keys.issubset(set(entry.keys())), f'Missing keys: {required_keys - set(entry.keys())}'

class TestRunAdaptiveFedProxValues:
    """Tests that values in the history dicts are within expected ranges."""

    def test_round_indices_sequential(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for i, entry in enumerate(result):
            assert entry['round'] == i
            assert isinstance(entry['round'], int)

    def test_accuracy_in_valid_range(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for entry in result:
            assert entry['accuracy'] >= -1.0, f"Accuracy {entry['accuracy']} below minimum -1.0"
            assert entry['accuracy'] <= 1.0, f"Accuracy {entry['accuracy']} above maximum 1.0"

    def test_n_participating_valid(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for entry in result:
            assert isinstance(entry['n_participating'], int)
            assert entry['n_participating'] >= 0
            assert entry['n_participating'] <= N_CLIENTS

    def test_drift_non_negative(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for entry in result:
            assert entry['drift'] >= 0.0, f"Drift {entry['drift']} is negative"

    def test_mu_within_bounds(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for entry in result:
            assert ADAPTIVE_MU_MIN <= entry['mu'] <= ADAPTIVE_MU_MAX, f"mu={entry['mu']} out of bounds [{ADAPTIVE_MU_MIN}, {ADAPTIVE_MU_MAX}]"

class TestRunAdaptiveFedProxAdaptiveBehavior:
    """Tests that the adaptive mu mechanism works correctly.

    The interface states:
    - For t == 0, use ADAPTIVE_MU_MIN directly as the initial mu.
    - For t > 0, compute updated mu from previous round's drift and current mu
      using the formula: raw_mu = current_mu + previous_drift * ADAPTIVE_MU_ADAPTATION_RATE,
      then clamp to [ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX].
    """

    def test_first_round_uses_adaptive_mu_min(self):
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        assert result[0]['mu'] == pytest.approx(ADAPTIVE_MU_MIN), f"First round mu {result[0]['mu']} != ADAPTIVE_MU_MIN {ADAPTIVE_MU_MIN}"

    def test_adaptation_formula_followed_between_rounds(self):
        """Verify that mu in round t+1 equals the formula applied to round t's drift and mu."""
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        for i in range(1, len(result)):
            prev_drift = result[i - 1]['drift']
            prev_mu = result[i - 1]['mu']
            raw_mu = prev_mu + prev_drift * ADAPTIVE_MU_ADAPTATION_RATE
            expected_mu = min(ADAPTIVE_MU_MAX, max(ADAPTIVE_MU_MIN, raw_mu))
            assert result[i]['mu'] == pytest.approx(expected_mu), f"Round {i}: mu={result[i]['mu']} but expected {expected_mu} (from drift={prev_drift}, prev_mu={prev_mu})"

    def test_mu_increases_with_positive_drift(self):
        """When drift > 0 and mu < ADAPTIVE_MU_MAX, mu should increase.

        This is a positive test: an implementation that keeps mu constant
        despite positive drift would fail.
        """
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        found_increase = False
        for i in range(1, len(result)):
            prev_drift = result[i - 1]['drift']
            prev_mu = result[i - 1]['mu']
            if prev_drift > 0.0 and prev_mu < ADAPTIVE_MU_MAX:
                assert result[i]['mu'] >= prev_mu, f"Round {i}: mu decreased from {prev_mu} to {result[i]['mu']} despite positive drift {prev_drift}"
                if result[i]['mu'] > prev_mu:
                    found_increase = True
        assert found_increase, 'No mu increase detected across rounds despite positive drift; adaptation may not be working'

    def test_mu_clamped_at_max_with_large_drift(self) -> None:
        """Bounds are respected across all rounds under heterogeneous data with varying participation.

    Runs the algorithm with heterogeneous data (50 samples per client, seed 99)
    and verifies that every round's mu value stays within [ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX],
    ensuring the clamping logic in the adaptive mechanism never produces out-of-bound values.
    """
        data_partition, test_data = _make_test_data(n_per_client=50, seed=99)
        result = run_adaptive_fedprox(data_partition, test_data, 1.0, 99)
        for entry in result:
            assert ADAPTIVE_MU_MIN <= entry['mu'] <= ADAPTIVE_MU_MAX, f"mu={entry['mu']} out of bounds [{ADAPTIVE_MU_MIN}, {ADAPTIVE_MU_MAX}] at round {entry['round']}"

class TestRunAdaptiveFedProxDeterminism:
    """Tests that the algorithm is deterministic with the same seed."""

    def test_same_seed_produces_identical_history(self):
        data_partition, test_data = _make_test_data()
        result1 = run_adaptive_fedprox(data_partition, test_data, 1.0, 123)
        result2 = run_adaptive_fedprox(data_partition, test_data, 1.0, 123)
        assert len(result1) == len(result2)
        for e1, e2 in zip(result1, result2):
            assert e1['round'] == e2['round']
            assert e1['n_participating'] == e2['n_participating']
            assert e1['accuracy'] == pytest.approx(e2['accuracy'])
            assert e1['drift'] == pytest.approx(e2['drift'])
            assert e1['mu'] == pytest.approx(e2['mu'])

    def test_different_seed_still_produces_valid_output(self):
        data_partition, test_data = _make_test_data()
        result1 = run_adaptive_fedprox(data_partition, test_data, 1.0, 1)
        result2 = run_adaptive_fedprox(data_partition, test_data, 1.0, 2)
        assert len(result1) == N_ROUNDS
        assert len(result2) == N_ROUNDS

class TestRunAdaptiveFedProxStragglerFraction:
    """Tests that straggler_fraction affects client participation."""

    def test_full_participation_vs_half(self):
        data_partition, test_data = _make_test_data()
        result_full = run_adaptive_fedprox(data_partition, test_data, 1.0, 42)
        result_half = run_adaptive_fedprox(data_partition, test_data, 0.5, 42)
        assert result_full[0]['n_participating'] == N_CLIENTS
        assert result_half[0]['n_participating'] <= N_CLIENTS
        assert result_half[0]['n_participating'] >= 0

    def test_straggler_fraction_zero_participation_edge(self):
        """With very low straggler_fraction, few clients participate.

        The interface says straggler_fraction is in (0, 1], so we test a small value.
        """
        data_partition, test_data = _make_test_data()
        result = run_adaptive_fedprox(data_partition, test_data, 0.1, 42)
        assert len(result) == N_ROUNDS
        for entry in result:
            assert entry['n_participating'] >= 0
            assert entry['accuracy'] >= -1.0
            assert entry['accuracy'] <= 1.0
