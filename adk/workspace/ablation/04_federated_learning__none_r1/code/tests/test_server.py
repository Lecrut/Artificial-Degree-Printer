import numpy as np
import pytest
from server import (
    run_federation,
    DEFAULT_N_ROUNDS,
    DEFAULT_LR,
    DEFAULT_LOCAL_EPOCHS,
    DEFAULT_BATCH_SIZE,
    DEFAULT_MU,
    DEFAULT_STRAGGLER_FRACTION,
)
from parameters import (
    N_FEATURES,
    N_CLASSES,
    N_CLIENTS,
    N_ROUNDS,
    LOCAL_EPOCHS,
    LEARNING_RATE,
    BATCH_SIZE,
    MU_VALUE,
    STRAGGLER_FRACTION,
)


def test_default_constants_match_parameters():
    assert DEFAULT_N_ROUNDS == N_ROUNDS
    assert DEFAULT_LR == LEARNING_RATE
    assert DEFAULT_LOCAL_EPOCHS == LOCAL_EPOCHS
    assert DEFAULT_BATCH_SIZE == BATCH_SIZE
    assert DEFAULT_MU == MU_VALUE
    assert DEFAULT_STRAGGLER_FRACTION == STRAGGLER_FRACTION


def _make_client_data(n_clients, n_features, n_classes, n_train_per_client=20, n_test=10, seed=42):
    rng = np.random.RandomState(seed)
    client_data = []
    for _ in range(n_clients):
        data = rng.randn(n_train_per_client, n_features)
        labels = rng.randint(0, n_classes, size=n_train_per_client).astype(np.int32)
        test_data = rng.randn(n_test, n_features)
        test_labels = rng.randint(0, n_classes, size=n_test).astype(np.int32)
        client_data.append({
            'data': data,
            'labels': labels,
            'test_data': test_data,
            'test_labels': test_labels,
        })
    return client_data


def test_returned_dict_has_exact_keys():
    client_data = _make_client_data(3, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=1, n_clients=3, mu=0.0, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'final_weights', 'round_accuracies', 'round_accuracy_deltas'}


def test_final_weights_shape():
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=42)
    assert isinstance(result['final_weights'], np.ndarray)
    assert result['final_weights'].shape == (N_FEATURES, N_CLASSES)


def test_round_accuracies_length_and_range():
    n_rounds = 5
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=n_rounds, n_clients=4, mu=0.1, straggler_fraction=0.2, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    accs = result['round_accuracies']
    assert isinstance(accs, list)
    assert len(accs) == n_rounds
    for a in accs:
        assert isinstance(a, float)
        assert 0.0 <= a <= 1.0


def test_round_accuracy_deltas_length_and_range():
    n_rounds = 6
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=n_rounds, n_clients=4, mu=0.1, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    deltas = result['round_accuracy_deltas']
    assert isinstance(deltas, list)
    assert len(deltas) == n_rounds - 1
    for d in deltas:
        assert isinstance(d, float)
        assert 0.0 <= d <= 1.0


def test_deltas_empty_when_single_round():
    client_data = _make_client_data(3, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=1, n_clients=3, mu=0.0, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    assert len(result['round_accuracies']) == 1
    assert result['round_accuracy_deltas'] == []


def test_determinism_same_seed():
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    r1 = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=0.2, lr=0.01, local_epochs=1, batch_size=32, seed=7)
    r2 = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=0.2, lr=0.01, local_epochs=1, batch_size=32, seed=7)
    assert np.array_equal(r1['final_weights'], r2['final_weights'])
    assert r1['round_accuracies'] == r2['round_accuracies']
    assert r1['round_accuracy_deltas'] == r2['round_accuracy_deltas']


def test_different_seeds_differ():
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    r1 = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=0.5, lr=0.01, local_epochs=1, batch_size=32, seed=1)
    r2 = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=0.5, lr=0.01, local_epochs=1, batch_size=32, seed=2)
    assert not np.array_equal(r1['final_weights'], r2['final_weights'])


def test_no_straggler_fraction_zero_means_all_active():
    client_data = _make_client_data(5, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=4, n_clients=5, mu=0.0, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    assert result['final_weights'].shape == (N_FEATURES, N_CLASSES)
    assert len(result['round_accuracies']) == 4
    assert not np.allclose(result['final_weights'], 0.0)


def test_straggler_fraction_one_weights_remain_zero():
    client_data = _make_client_data(4, N_FEATURES, N_CLASSES)
    result = run_federation(client_data, n_rounds=3, n_clients=4, mu=0.1, straggler_fraction=1.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    assert np.allclose(result['final_weights'], 0.0)


def test_zero_training_samples_keeps_weights_zero():
    client_data = _make_client_data(3, N_FEATURES, N_CLASSES, n_train_per_client=0, n_test=5)
    result = run_federation(client_data, n_rounds=2, n_clients=3, mu=0.1, straggler_fraction=0.0, lr=0.01, local_epochs=1, batch_size=32, seed=0)
    assert np.allclose(result['final_weights'], 0.0)


def test_learning_improves_accuracy():
    rng = np.random.RandomState(99)
    n_features = N_FEATURES
    n_classes = N_CLASSES
    true_w = rng.randn(n_features, n_classes)
    client_data = []
    for _ in range(5):
        n_train = 60
        X = rng.randn(n_train, n_features)
        logits = X @ true_w
        labels = np.argmax(logits, axis=1).astype(np.int32)
        X_te = rng.randn(40, n_features)
        logits_te = X_te @ true_w
        te_labels = np.argmax(logits_te, axis=1).astype(np.int32)
        client_data.append({'data': X, 'labels': labels, 'test_data': X_te, 'test_labels': te_labels})
    result = run_federation(client_data, n_rounds=20, n_clients=5, mu=0.0, straggler_fraction=0.0, lr=0.05, local_epochs=3, batch_size=16, seed=42)
    initial_acc = result['round_accuracies'][0]
    final_acc = result['round_accuracies'][-1]
    assert final_acc > initial_acc


def test_proximal_reduces_weight_drift_vs_fedavg():
    rng = np.random.RandomState(123)
    n_features = N_FEATURES
    n_classes = N_CLASSES
    client_data = []
    for _ in range(4):
        n_train = 50
        X = rng.randn(n_train, n_features)
        labels = rng.randint(0, n_classes, size=n_train).astype(np.int32)
        X_te = rng.randn(20, n_features)
        te_labels = rng.randint(0, n_classes, size=20).astype(np.int32)
        client_data.append({'data': X, 'labels': labels, 'test_data': X_te, 'test_labels': te_labels})
    r_fedavg = run_federation(client_data, n_rounds=10, n_clients=4, mu=0.0, straggler_fraction=0.0, lr=0.1, local_epochs=1, batch_size=32, seed=42)
    r_prox = run_federation(client_data, n_rounds=10, n_clients=4, mu=1.0, straggler_fraction=0.0, lr=0.1, local_epochs=1, batch_size=32, seed=42)
    deltas_fedavg = r_fedavg['round_accuracy_deltas']
    deltas_prox = r_prox['round_accuracy_deltas']
    var_fedavg = float(np.var(deltas_fedavg, ddof=0)) if deltas_fedavg else 0.0
    var_prox = float(np.var(deltas_prox, ddof=0)) if deltas_prox else 0.0
    assert var_prox < var_fedavg
