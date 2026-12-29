"""Unit tests for fedavg.train_fedavg."""
import numpy as np
import pytest
from model import LogisticRegression
from fedavg import train_fedavg
N_FEATURES = 3
N_CLASSES = 3
N_CLIENTS = 3
N_SAMPLES = 20
NUM_ROUNDS = 5
SEED = 42

def _make_model():
    np.random.seed(SEED)
    return LogisticRegression(N_FEATURES, N_CLASSES)

def _make_client_data(n_clients=N_CLIENTS, n_samples=N_SAMPLES, n_features=N_FEATURES, n_classes=N_CLASSES):
    rng = np.random.default_rng(SEED)
    data = {}
    for k in range(n_clients):
        data[k] = {'X': rng.standard_normal((n_samples, n_features)), 'y': rng.integers(0, n_classes, size=n_samples), 'n_samples': n_samples}
    return data

def _make_test_data(n_samples=30):
    rng = np.random.default_rng(SEED + 1)
    return {'X': rng.standard_normal((n_samples, N_FEATURES)), 'y': rng.integers(0, N_CLASSES, size=n_samples)}

def _make_separable_data(n_clients=2, n_per_class=60, n_features=N_FEATURES, n_classes=N_CLASSES):
    rng = np.random.default_rng(SEED)
    class_means = np.array([np.zeros(n_features), np.full(n_features, 8.0), np.full(n_features, 16.0)])
    data = {}
    for k in range(n_clients):
        xs, ys = ([], [])
        for c in range(n_classes):
            xs.append(class_means[c] + 0.3 * rng.standard_normal((n_per_class, n_features)))
            ys.append(np.full(n_per_class, c))
        data[k] = {'X': np.vstack(xs), 'y': np.concatenate(ys), 'n_samples': len(ys[0])}
    test = {'X': class_means + 0.3 * rng.standard_normal((n_classes, n_features)), 'y': np.arange(n_classes)}
    return (data, test)

def _run_basic():
    model = _make_model()
    client_data = _make_client_data()
    test_data = _make_test_data()
    rng = np.random.default_rng(SEED)
    active = list(range(N_CLIENTS))
    return train_fedavg(model, client_data, test_data, NUM_ROUNDS, active, lr=0.01, local_epochs=2, batch_size=10, rng=rng)

def test_return_dict_has_exactly_four_keys():
    result = _run_basic()
    assert isinstance(result, dict)
    assert set(result.keys()) == {'round_accuracies', 'round_losses', 'round_train_losses', 'active_clients'}

def test_round_accuracies_is_list_of_floats_in_zero_one():
    result = _run_basic()
    accs = result['round_accuracies']
    assert isinstance(accs, list)
    assert len(accs) == NUM_ROUNDS
    for a in accs:
        assert isinstance(a, float)
        assert 0.0 <= a <= 1.0

def test_round_losses_is_float():
    result = _run_basic()
    assert isinstance(result['round_losses'], float)
    assert result['round_losses'] >= 0.0

def test_round_train_losses_is_list_of_floats_length_num_rounds():
    result = _run_basic()
    losses = result['round_train_losses']
    assert isinstance(losses, list)
    assert len(losses) == NUM_ROUNDS
    for v in losses:
        assert isinstance(v, float)

def test_active_clients_echoes_input():
    active = list(range(N_CLIENTS))
    result = _run_basic()
    assert result['active_clients'] == active

def test_num_rounds_zero_returns_empty_lists():
    model = _make_model()
    client_data = _make_client_data()
    test_data = _make_test_data()
    rng = np.random.default_rng(SEED)
    result = train_fedavg(model, client_data, test_data, 0, list(range(N_CLIENTS)), lr=0.01, local_epochs=2, batch_size=10, rng=rng)
    assert result['round_accuracies'] == []
    assert result['round_train_losses'] == []

def test_determinism_same_rng_same_result():

    def run():
        m = _make_model()
        cd = _make_client_data()
        td = _make_test_data()
        rng = np.random.default_rng(123)
        return train_fedavg(m, cd, td, 3, [0, 1, 2], lr=0.01, local_epochs=2, batch_size=10, rng=rng)
    r1 = run()
    r2 = run()
    assert r1['round_accuracies'] == r2['round_accuracies']
    assert np.isclose(r1['round_losses'], r2['round_losses'])

def test_model_updated_in_place_not_identity():
    model = _make_model()
    W_before = model.W.copy()
    b_before = model.b.copy()
    client_data = _make_client_data()
    test_data = _make_test_data()
    rng = np.random.default_rng(SEED)
    train_fedavg(model, client_data, test_data, NUM_ROUNDS, list(range(N_CLIENTS)), lr=0.01, local_epochs=3, batch_size=10, rng=rng)
    assert not np.array_equal(model.W, W_before)
    assert not np.array_equal(model.b, b_before)

def test_model_shapes_unchanged():
    model = _make_model()
    client_data = _make_client_data()
    test_data = _make_test_data()
    rng = np.random.default_rng(SEED)
    train_fedavg(model, client_data, test_data, NUM_ROUNDS, list(range(N_CLIENTS)), lr=0.01, local_epochs=2, batch_size=10, rng=rng)
    assert model.W.shape == (N_CLASSES, N_FEATURES)
    assert model.b.shape == (N_CLASSES,)

def test_single_client_matches_direct_training():
    model = _make_model()
    W_snap = model.W.copy()
    b_snap = model.b.copy()
    rng = np.random.default_rng(99)
    X = np.random.default_rng(55).standard_normal((40, N_FEATURES))
    y = np.random.default_rng(66).integers(0, N_CLASSES, size=40)
    td = {'X': X[:20], 'y': y[:20]}
    lr, epochs, bs = (0.01, 3, 10)
    client_data = {0: {'X': X, 'y': y, 'n_samples': 40}}
    train_fedavg(model, client_data, td, 1, [0], lr=lr, local_epochs=epochs, batch_size=bs, rng=rng)
    model.W = W_snap
    model.b = b_snap
    perm_rng = np.random.default_rng(99)
    for _ in range(epochs):
        idx = perm_rng.permutation(40)
        for start in range(0, 40, bs):
            batch_idx = idx[start:start + bs]
            grad = model.gradient(X[batch_idx], y[batch_idx])
            model.W -= lr * grad['W']
            model.b -= lr * grad['b']
    fedavg_model = _make_model()
    rng2 = np.random.default_rng(99)
    train_fedavg(fedavg_model, client_data, td, 1, [0], lr=lr, local_epochs=epochs, batch_size=bs, rng=rng2)
    assert np.allclose(model.W, fedavg_model.W)
    assert model.W.shape == (N_CLASSES, N_FEATURES)

def test_weighted_average_single_dominant_client():
    model = _make_model()
    rng = np.random.default_rng(SEED)
    X_big = np.random.default_rng(10).standard_normal((100, N_FEATURES))
    y_big = np.random.default_rng(11).integers(0, N_CLASSES, size=100)
    X_sm = np.random.default_rng(12).standard_normal((2, N_FEATURES))
    y_sm = np.random.default_rng(13).integers(0, N_CLASSES, size=2)
    td = {'X': X_big[:20], 'y': y_big[:20]}
    client_data = {0: {'X': X_big, 'y': y_big, 'n_samples': 100}, 1: {'X': X_sm, 'y': y_sm, 'n_samples': 2}}
    result = train_fedavg(model, client_data, td, 3, [0, 1], lr=0.01, local_epochs=2, batch_size=16, rng=rng)
    assert len(result['round_accuracies']) == 3
    assert 0.0 <= result['round_accuracies'][-1] <= 1.0

def test_accuracy_improves_on_separable_data():
    model = _make_model()
    client_data, test_data = _make_separable_data()
    rng = np.random.default_rng(SEED)
    result = train_fedavg(model, client_data, test_data, 10, list(client_data.keys()), lr=0.1, local_epochs=5, batch_size=30, rng=rng)
    assert result['round_accuracies'][-1] > 0.5

def test_round_train_losses_positive_on_separable():
    model = _make_model()
    client_data, test_data = _make_separable_data()
    rng = np.random.default_rng(SEED)
    result = train_fedavg(model, client_data, test_data, 5, list(client_data.keys()), lr=0.1, local_epochs=3, batch_size=30, rng=rng)
    for v in result['round_train_losses']:
        assert v > 0.0
