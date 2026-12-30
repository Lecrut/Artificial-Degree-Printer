"""Unit tests for methods.py (FedAvg and FedProx federated learning strategies)."""
import numpy as np
import pytest
from methods import fed_avg, fed_prox, DEFAULT_SEED, N_CLIENTS


def _make_simple_data(n_clients=3, n_samples_per=20, n_features=3, n_classes=3, seed=42):
    """Build simple synthetic data for testing methods."""
    rng = np.random.default_rng(seed)
    centroids = rng.standard_normal((n_classes, n_features)) * 2.0
    X_clients = []
    y_clients = []
    for _ in range(n_clients):
        labels = rng.integers(0, n_classes, size=n_samples_per)
        X_c = centroids[labels] + rng.standard_normal((n_samples_per, n_features)) * 0.3
        X_clients.append(X_c)
        y_clients.append(labels)
    n_test = 30
    test_labels = np.arange(n_test) % n_classes
    X_test = centroids[test_labels] + rng.standard_normal((n_test, n_features)) * 0.3
    y_test = test_labels
    return (X_clients, y_clients, X_test, y_test)


class TestFedAvg:
    """Tests for the fed_avg function."""

    def test_return_keys(self):
        """fed_avg returns a dict with all required keys."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=2, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        expected_keys = {'final_test_loss', 'final_test_accuracy', 'per_round_accuracies', 'per_round_losses'}
        assert isinstance(result, dict)
        assert expected_keys.issubset(set(result.keys()))

    def test_list_lengths_match_n_rounds(self):
        """Per-round lists have exactly n_rounds entries."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        n_rounds = 5
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=n_rounds, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        assert len(result['per_round_accuracies']) == n_rounds
        assert len(result['per_round_losses']) == n_rounds

    def test_accuracies_in_range(self):
        """All per-round accuracies are in [0.0, 1.0]."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        for acc in result['per_round_accuracies']:
            assert 0.0 <= acc <= 1.0
        assert 0.0 <= result['final_test_accuracy'] <= 1.0

    def test_alias_consistency(self):
        """per_round_accuracies and per_round_losses are independent list objects."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        assert result['per_round_accuracies'] is not result['per_round_losses']

    def test_final_accuracy_matches_last_round(self):
        """final_test_accuracy equals the last entry of per_round_accuracies."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        assert result['final_test_accuracy'] == pytest.approx(result['per_round_accuracies'][-1])

    def test_final_test_loss_is_float(self):
        """final_test_loss is a numeric float >= 0."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=2, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        assert isinstance(result['final_test_loss'], float)
        assert result['final_test_loss'] >= 0.0

    def test_zero_rounds_returns_empty(self):
        """n_rounds=0 returns a dict with empty lists."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=0, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        assert result['per_round_accuracies'] == []
        assert result['per_round_losses'] == []

    def test_determinism(self):
        """Same seed and arguments produce identical results."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        r1 = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.2, seed=DEFAULT_SEED)
        r2 = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.2, seed=DEFAULT_SEED)
        assert r1['per_round_accuracies'] == r2['per_round_accuracies']
        assert r1['per_round_losses'] == r2['per_round_losses']

    def test_learns_on_separable_data(self):
        """FedAvg improves accuracy over rounds on separable data (positive test)."""
        X_clients, y_clients, X_test, y_test = _make_simple_data(n_clients=3, n_samples_per=40, n_features=3, n_classes=3, seed=7)
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=10, lr=0.05, local_epochs=5, straggler_rate=0.0, seed=42)
        assert result['final_test_accuracy'] > 0.4

    def test_losses_are_non_negative(self):
        """Per-round losses are non-negative (cross-entropy)."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.0, seed=42)
        for loss in result['per_round_losses']:
            assert loss >= 0.0

    def test_straggler_full_dropout(self):
        """When straggler_rate=1.0 all clients are stragglers; result dict is still valid and well-formed."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=1.0, seed=42)
        assert isinstance(result, dict)
        assert len(result['per_round_accuracies']) == 3
        assert len(result['per_round_losses']) == 3
        for acc in result['per_round_accuracies']:
            assert 0.0 <= acc <= 1.0
        for loss in result['per_round_losses']:
            assert loss >= 0.0


class TestFedProx:
    """Tests for the fed_prox function."""

    def test_return_keys(self):
        """fed_prox returns a dict with all required keys."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=2, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        expected_keys = {'final_test_loss', 'final_test_accuracy', 'per_round_accuracies', 'per_round_losses'}
        assert isinstance(result, dict)
        assert expected_keys.issubset(set(result.keys()))

    def test_list_lengths_match_n_rounds(self):
        """Per-round lists have exactly n_rounds entries."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        n_rounds = 4
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=n_rounds, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert len(result['per_round_accuracies']) == n_rounds
        assert len(result['per_round_losses']) == n_rounds

    def test_accuracies_in_range(self):
        """All per-round accuracies are in [0.0, 1.0]."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        for acc in result['per_round_accuracies']:
            assert 0.0 <= acc <= 1.0
        assert 0.0 <= result['final_test_accuracy'] <= 1.0

    def test_alias_consistency(self):
        """per_round_accuracies and per_round_losses are independent list objects."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert result['per_round_accuracies'] is not result['per_round_losses']

    def test_final_accuracy_matches_last_round(self):
        """final_test_accuracy equals the last entry of per_round_accuracies."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert result['final_test_accuracy'] == pytest.approx(result['per_round_accuracies'][-1])

    def test_final_test_loss_is_float(self):
        """final_test_loss is a numeric float >= 0."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=2, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert isinstance(result['final_test_loss'], float)
        assert result['final_test_loss'] >= 0.0

    def test_zero_rounds_returns_empty(self):
        """n_rounds=0 returns a dict with empty lists."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=0, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert result['per_round_accuracies'] == []
        assert result['per_round_losses'] == []

    def test_determinism(self):
        """Same seed and arguments produce identical results."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        r1 = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.2, seed=DEFAULT_SEED)
        r2 = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=0.2, seed=DEFAULT_SEED)
        assert r1['per_round_accuracies'] == r2['per_round_accuracies']
        assert r1['per_round_losses'] == r2['per_round_losses']

    def test_learns_on_separable_data(self):
        """FedProx improves accuracy over rounds on separable data (positive test)."""
        X_clients, y_clients, X_test, y_test = _make_simple_data(n_clients=3, n_samples_per=40, n_features=3, n_classes=3, seed=7)
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=10, lr=0.05, local_epochs=5, prox_mut=0.01, straggler_rate=0.0, seed=42)
        assert result['final_test_accuracy'] > 0.4

    def test_prox_mut_zero_matches_fed_avg(self):
        """When prox_mut=0.0, fed_prox behaves identically to fed_avg."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        r_avg = fed_avg(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, straggler_rate=0.2, seed=42)
        r_prox = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.0, straggler_rate=0.2, seed=42)
        assert r_prox['per_round_accuracies'] == pytest.approx(r_avg['per_round_accuracies'], abs=1e-6)
        assert r_prox['per_round_losses'] == pytest.approx(r_avg['per_round_losses'], abs=1e-6)

    def test_straggler_full_dropout(self):
        """When straggler_rate=1.0 all clients are stragglers; result dict is still valid and well-formed."""
        X_clients, y_clients, X_test, y_test = _make_simple_data()
        result = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=3, lr=0.01, local_epochs=1, prox_mut=0.01, straggler_rate=1.0, seed=42)
        assert isinstance(result, dict)
        assert len(result['per_round_accuracies']) == 3
        assert len(result['per_round_losses']) == 3
        for acc in result['per_round_accuracies']:
            assert 0.0 <= acc <= 1.0
        for loss in result['per_round_losses']:
            assert loss >= 0.0

    def test_prox_regularization_changes_path(self):
        """FedProx with non-zero prox_mut produces different training losses than prox_mut=0
        under heterogeneity (positive test: proximal term changes the optimization path)."""
        rng = np.random.default_rng(99)
        n_classes = 3
        n_features = 3
        centroids = rng.standard_normal((n_classes, n_features)) * 3.0
        X_clients = []
        y_clients = []
        for c in range(n_classes):
            X_c = centroids[c] + rng.standard_normal((20, n_features)) * 0.3
            X_clients.append(X_c)
            y_clients.append(np.full(20, c))
        n_test = 30
        test_labels = np.arange(n_test) % n_classes
        X_test = centroids[test_labels] + rng.standard_normal((n_test, n_features)) * 0.3
        y_test = test_labels
        r_prox0 = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=5, lr=0.05, local_epochs=3, prox_mut=0.0, straggler_rate=0.0, seed=42)
        r_prox1 = fed_prox(X_clients, y_clients, X_test, y_test, n_rounds=5, lr=0.05, local_epochs=3, prox_mut=1.0, straggler_rate=0.0, seed=42)
        assert r_prox0['per_round_losses'] != r_prox1['per_round_losses']


class TestDefaultSeed:
    """Tests for the DEFAULT_SEED constant."""

    def test_default_seed_is_int(self):
        """DEFAULT_SEED is an integer."""
        assert isinstance(DEFAULT_SEED, int)


class TestNClientConst:
    """Tests for the N_CLIENTS constant."""

    def test_n_clients_is_int(self):
        """N_CLIENTS is an integer."""
        assert isinstance(N_CLIENTS, int)

    def test_n_clients_positive(self):
        """N_CLIENTS is a positive number."""
        assert N_CLIENTS > 0
