"""Unit tests for run_fedavg in fedavg.py."""
import pytest
import numpy as np
from fedavg import run_fedavg
from parameters import (
    N_CLIENTS,
    N_ROUNDS,
    N_FEATURES,
    N_CLASSES,
    N_SAMPLES,
    RANDOM_SEED,
)


def _make_synthetic_partition():
    """Build a deterministic data partition for N_CLIENTS clients.

    Each client receives samples from well-separated Gaussian class
    centres so that logistic regression can learn meaningful boundaries.
    """
    rng = np.random.default_rng(RANDOM_SEED)
    n_local = N_SAMPLES // N_CLIENTS
    clients = []
    for _ in range(N_CLIENTS):
        x_parts = []
        y_parts = []
        n_cls = max(n_local // N_CLASSES, 1)
        for c in range(N_CLASSES):
            centre = np.zeros(N_FEATURES)
            centre[c % N_FEATURES] = 5.0
            x_cls = rng.normal(centre, 0.8, size=(n_cls, N_FEATURES))
            y_cls = np.full(n_cls, c, dtype=int)
            x_parts.append(x_cls)
            y_parts.append(y_cls)
        x_local = np.vstack(x_parts)
        y_local = np.concatenate(y_parts)
        clients.append((x_local, y_local))
    return clients


def _make_test_set():
    """Build a balanced synthetic test set."""
    rng = np.random.default_rng(RANDOM_SEED + 999)
    samples_per_class = 20
    x_parts = []
    y_parts = []
    for c in range(N_CLASSES):
        centre = np.zeros(N_FEATURES)
        centre[c % N_FEATURES] = 5.0
        x_c = rng.normal(centre, 0.8, size=(samples_per_class, N_FEATURES))
        y_c = np.full(samples_per_class, c, dtype=int)
        x_parts.append(x_c)
        y_parts.append(y_c)
    x_test = np.vstack(x_parts)
    y_test = np.concatenate(y_parts)
    return (x_test, y_test)


@pytest.fixture
def data_partition():
    partition = _make_synthetic_partition()
    assert isinstance(partition, list), "Partition must be a list"
    assert len(partition) == N_CLIENTS, (
        f"Expected {N_CLIENTS} clients in partition, got {len(partition)}"
    )
    for i, (x_i, y_i) in enumerate(partition):
        assert x_i.shape[0] == y_i.shape[0], (
            f"Client {i}: x and y length mismatch"
        )
    return partition


@pytest.fixture
def test_data():
    data = _make_test_set()
    x_test, y_test = data
    assert x_test.shape[0] == y_test.shape[0], (
        "Test x and y must have the same number of samples"
    )
    assert x_test.shape[1] == N_FEATURES, (
        f"Test x must have {N_FEATURES} features, got {x_test.shape[1]}"
    )
    assert len(np.unique(y_test)) == N_CLASSES, (
        f"Test set must cover all {N_CLASSES} classes"
    )
    return data


def test_returns_list_of_round_dicts(data_partition, test_data):
    """run_fedavg must return a list of N_ROUNDS dicts with declared keys."""
    result = run_fedavg(data_partition, test_data, straggler_fraction=0.0, seed=42)
    assert isinstance(result, list), (
        f"Expected list, got {type(result).__name__}"
    )
    assert len(result) == N_ROUNDS, (
        f"Expected {N_ROUNDS} entries, got {len(result)}"
    )
    for i, entry in enumerate(result):
        assert isinstance(entry, dict), (
            f"Entry {i} is not a dict"
        )
        assert 'round' in entry, f"Missing 'round' key in entry {i}"
        assert 'accuracy' in entry, f"Missing 'accuracy' key in entry {i}"
        assert 'n_participating' in entry, (
            f"Missing 'n_participating' key in entry {i}"
        )
        assert 'drift' in entry, f"Missing 'drift' key in entry {i}"
        assert entry['round'] == i, (
            f"Expected round {i}, got {entry['round']}"
        )


def test_accuracy_improves_over_rounds(data_partition, test_data):
    """Final accuracy must exceed initial accuracy.

    Verifies genuine training: a do-nothing or random-weights
    implementation would fail this assertion.
    """
    result = run_fedavg(data_partition, test_data, straggler_fraction=0.0, seed=42)
    first_accuracy = float(result[0]['accuracy'])
    last_accuracy = float(result[-1]['accuracy'])
    assert last_accuracy > first_accuracy, (
        f"FedAvg did not improve accuracy: "
        f"round 0 = {first_accuracy:.4f}, round -1 = {last_accuracy:.4f}"
    )


def test_all_clients_participate_when_no_stragglers(data_partition, test_data):
    """With straggler_fraction=0.0 every round must include all N_CLIENTS clients."""
    result = run_fedavg(data_partition, test_data, straggler_fraction=0.0, seed=42)
    for entry in result:
        assert entry['n_participating'] == N_CLIENTS, (
            f"Round {entry['round']}: expected {N_CLIENTS} participants, "
            f"got {entry['n_participating']}"
        )


def test_straggler_fraction_reduces_participation(data_partition, test_data):
    """With straggler_fraction=0.5 some clients must be excluded."""
    result = run_fedavg(data_partition, test_data, straggler_fraction=0.5, seed=42)
    total_participating = sum(e['n_participating'] for e in result)
    max_possible = N_ROUNDS * N_CLIENTS
    assert total_participating < max_possible, (
        f"Straggler fraction 0.5 should exclude clients: "
        f"total participating {total_participating} == max {max_possible}"
    )
    for entry in result:
        assert entry['n_participating'] >= 0, (
            f"Round {entry['round']}: negative participation"
        )
        assert entry['n_participating'] <= N_CLIENTS, (
            f"Round {entry['round']}: exceeds total clients"
        )


def test_deterministic_with_same_seed(data_partition, test_data):
    """Two calls with the same seed must yield identical histories."""
    result_a = run_fedavg(data_partition, test_data, straggler_fraction=0.2, seed=123)
    result_b = run_fedavg(data_partition, test_data, straggler_fraction=0.2, seed=123)
    assert len(result_a) == len(result_b), "Different lengths for same seed"
    for entry_a, entry_b in zip(result_a, result_b):
        assert entry_a['round'] == entry_b['round']
        assert np.isclose(
            float(entry_a['accuracy']), float(entry_b['accuracy'])
        ), (
            f"Round {entry_a['round']}: accuracy differs across runs"
        )
        assert entry_a['n_participating'] == entry_b['n_participating'], (
            f"Round {entry_a['round']}: n_participating differs"
        )
        assert np.isclose(
            float(entry_a['drift']), float(entry_b['drift'])
        ), (
            f"Round {entry_a['round']}: drift differs across runs"
        )


def test_accuracies_and_drifts_are_finite(data_partition, test_data):
    """Every accuracy and drift in the history must be a finite number."""
    result = run_fedavg(data_partition, test_data, straggler_fraction=0.0, seed=42)
    for entry in result:
        acc = float(entry['accuracy'])
        assert np.isfinite(acc), (
            f"Round {entry['round']}: accuracy is not finite ({acc})"
        )
        drift = float(entry['drift'])
        assert np.isfinite(drift), (
            f"Round {entry['round']}: drift is not finite ({drift})"
        )
