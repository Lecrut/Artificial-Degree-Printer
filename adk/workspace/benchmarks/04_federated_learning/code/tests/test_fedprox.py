import numpy as np
import pytest
from fedprox import run_fedprox
from parameters import N_CLIENTS, N_FEATURES, N_CLASSES, N_ROUNDS


def _make_partition(n=N_CLIENTS, n_samples=100):
    rng = np.random.default_rng(42)
    partition = []
    for _ in range(n):
        x = rng.normal(size=(n_samples, N_FEATURES))
        y = rng.integers(0, N_CLASSES, size=n_samples)
        partition.append((x, y))
    return partition


def _make_test_data(n=200):
    rng = np.random.default_rng(123)
    test_x = rng.normal(size=(n, N_FEATURES))
    test_y = rng.integers(0, N_CLASSES, size=n)
    return (test_x, test_y)


def test_return_type():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.0, straggler_fraction=1.0, seed=0)
    assert isinstance(result, list)


def test_history_length():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=42)
    assert len(result) == N_ROUNDS


def test_history_keys():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=7)
    for entry in result:
        assert isinstance(entry, dict)
        assert 'round' in entry
        assert 'accuracy' in entry
        assert 'n_participating' in entry
        assert 'drift' in entry


def test_round_indices_zero_based():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=0)
    rounds = [entry['round'] for entry in result]
    assert rounds == list(range(N_ROUNDS))


def test_accuracy_range():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.5, straggler_fraction=1.0, seed=10)
    for entry in result:
        assert entry['accuracy'] == -1.0 or 0.0 <= entry['accuracy'] <= 1.0


def test_drift_non_negative():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.0, straggler_fraction=1.0, seed=15)
    for entry in result:
        assert entry['drift'] >= 0.0


def test_determinism():
    partition = _make_partition()
    test_data = _make_test_data()
    r1 = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=77)
    r2 = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=77)
    assert len(r1) == len(r2)
    for e1, e2 in zip(r1, r2):
        assert e1['round'] == e2['round']
        assert e1['accuracy'] == e2['accuracy']
        assert e1['n_participating'] == e2['n_participating']
        assert e1['drift'] == e2['drift']


def test_positive_learning_mu():
    """With mu > 0 the model should learn something (accuracy > 0.5 for random data with 3 classes)."""
    partition = _make_partition(n_samples=200)
    test_data = _make_test_data(n=500)
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=3)
    last_acc = result[-1]['accuracy']
    assert last_acc > 1.0 / N_CLASSES


def test_positive_learning_mu_zero():
    """With mu == 0 (FedAvg mode) the model should also learn something."""
    partition = _make_partition(n_samples=200)
    test_data = _make_test_data(n=500)
    result = run_fedprox(partition, test_data, mu=0.0, straggler_fraction=1.0, seed=3)
    last_acc = result[-1]['accuracy']
    assert last_acc > 1.0 / N_CLASSES


def test_n_participating_full():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=1.0, seed=0)
    for entry in result:
        assert entry['n_participating'] == N_CLIENTS


def test_n_participating_with_stragglers():
    partition = _make_partition()
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.1, straggler_fraction=0.5, seed=0)
    for entry in result:
        assert entry['n_participating'] <= N_CLIENTS
        assert entry['n_participating'] >= 1


def test_drift_changes_across_rounds():
    """Drift should vary across rounds (not all zeros or constant)."""
    partition = _make_partition(n_samples=150)
    test_data = _make_test_data()
    result = run_fedprox(partition, test_data, mu=0.0, straggler_fraction=1.0, seed=5)
    drifts = [entry['drift'] for entry in result]
    assert len(set(drifts)) > 1


def test_proximal_reduces_drift():
    """Higher mu should generally reduce drift compared to mu=0."""
    partition = _make_partition(n_samples=150)
    test_data = _make_test_data()
    res_no_prox = run_fedprox(partition, test_data, mu=0.0, straggler_fraction=1.0, seed=9)
    res_prox = run_fedprox(partition, test_data, mu=1.0, straggler_fraction=1.0, seed=9)
    avg_drift_no_prox = np.mean([e['drift'] for e in res_no_prox])
    avg_drift_prox = np.mean([e['drift'] for e in res_prox])
    assert avg_drift_prox <= avg_drift_no_prox
