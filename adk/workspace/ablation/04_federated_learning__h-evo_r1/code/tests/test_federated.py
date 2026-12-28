import numpy as np
import pytest
from model import LogisticRegression
from federated import select_clients, simulate_stragglers, aggregate, local_train_fedavg, local_train_fedprox, federated_round


def _make_simple_dataset(n_samples=60, n_features=3, n_classes=3, seed=42):
    """Create a simple linearly-separable-ish synthetic dataset for testing."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n_samples, n_features))
    true_w = rng.standard_normal((n_features, n_classes))
    logits = X @ true_w
    y = np.argmax(logits, axis=1)
    return (X, y)


# ---- select_clients ----

def test_select_clients_full_fraction():
    result = select_clients(10, 1.0, seed=0)
    assert result == list(range(10))


def test_select_clients_partial_fraction():
    result = select_clients(10, 0.5, seed=0)
    assert len(result) == 5
    assert all(isinstance(idx, int) for idx in result)
    assert result == sorted(result)
    assert len(set(result)) == len(result)
    assert all(0 <= idx < 10 for idx in result)


def test_select_clients_zero_fraction():
    result = select_clients(10, 0.0, seed=0)
    assert len(result) >= 1
    assert all(0 <= idx < 10 for idx in result)


def test_select_clients_deterministic():
    r1 = select_clients(20, 0.3, seed=7)
    r2 = select_clients(20, 0.3, seed=7)
    assert r1 == r2


def test_select_clients_different_seeds():
    r1 = select_clients(20, 0.5, seed=1)
    r2 = select_clients(20, 0.5, seed=2)
    assert r1 != r2


def test_select_clients_fraction_rounds():
    result = select_clients(7, 0.3, seed=0)
    assert len(result) == 2


# ---- simulate_stragglers ----

def test_simulate_stragglers_no_dropout():
    datasets = [(_make_simple_dataset(10, seed=i)) for i in range(5)]
    result = simulate_stragglers(datasets, dropout_rate=0.0, seed=0)
    assert len(result) == 5
    assert all(r is not None for r in result)


def test_simulate_stragglers_full_dropout():
    datasets = [(_make_simple_dataset(10, seed=i)) for i in range(5)]
    result = simulate_stragglers(datasets, dropout_rate=1.0, seed=0)
    assert len(result) == 5
    non_none = [r for r in result if r is not None]
    assert len(non_none) >= 1


def test_simulate_stragglers_deterministic():
    datasets = [(_make_simple_dataset(10, seed=i)) for i in range(5)]
    r1 = simulate_stragglers(datasets, dropout_rate=0.3, seed=5)
    r2 = simulate_stragglers(datasets, dropout_rate=0.3, seed=5)
    for a, b in zip(r1, r2):
        assert (a is None) == (b is None)


def test_simulate_stragglers_partial_dropout():
    datasets = [
        (np.random.default_rng(i).standard_normal((20, 3)),
         np.random.default_rng(i).integers(0, 3, size=20))
        for i in range(10)
    ]
    result = simulate_stragglers(datasets, dropout_rate=0.5, seed=42)
    assert len(result) == 10
    non_none = [r for r in result if r is not None]
    assert len(non_none) >= 1
    assert len(non_none) < 10


# ---- aggregate ----

def test_aggregate_basic():
    w1 = {'W': np.array([[1.0, 2.0], [3.0, 4.0]]), 'b': np.array([0.5, 0.5])}
    w2 = {'W': np.array([[3.0, 4.0], [5.0, 6.0]]), 'b': np.array([1.5, 1.5])}
    sizes = [10, 20]
    result = aggregate([w1, w2], sizes)
    expected_W = (10 * w1['W'] + 20 * w2['W']) / 30
    expected_b = (10 * w1['b'] + 20 * w2['b']) / 30
    assert np.allclose(result['W'], expected_W)
    assert np.allclose(result['b'], expected_b)
    assert result['total_samples'] == 30


def test_aggregate_equal_weights():
    w1 = {'W': np.array([[1.0]]), 'b': np.array([0.0])}
    w2 = {'W': np.array([[3.0]]), 'b': np.array([2.0])}
    sizes = [10, 10]
    result = aggregate([w1, w2], sizes)
    assert np.allclose(result['W'], np.array([[2.0]]))
    assert np.allclose(result['b'], np.array([1.0]))


def test_aggregate_single_client():
    w1 = {'W': np.array([[5.0, 6.0]]), 'b': np.array([3.0])}
    result = aggregate([w1], [7])
    assert np.allclose(result['W'], w1['W'])
    assert np.allclose(result['b'], w1['b'])
    assert result['total_samples'] == 7


def test_aggregate_empty_raises():
    with pytest.raises(ValueError):
        aggregate([], [])


def test_aggregate_all_zero_sizes():
    w1 = {'W': np.array([[1.0]]), 'b': np.array([0.0])}
    w2 = {'W': np.array([[3.0]]), 'b': np.array([2.0])}
    result = aggregate([w1, w2], [0, 0])
    assert np.allclose(result['W'], np.array([[2.0]]))
    assert result['total_samples'] == 0


def test_aggregate_returns_correct_shape():
    w1 = {'W': np.zeros((4, 5)), 'b': np.zeros(5)}
    result = aggregate([w1], [10])
    assert result['W'].shape == (4, 5)
    assert result['b'].shape == (5,)


# ---- local_train_fedavg ----

def test_local_train_fedavg_returns_dict():
    data = _make_simple_dataset()
    model = LogisticRegression(n_features=3, n_classes=3, seed=42)
    result = local_train_fedavg(model, data, n_epochs=2, batch_size=16, lr=0.01, seed=0)
    assert 'W' in result
    assert 'b' in result
    assert 'n_samples' in result
    assert 'loss' in result
    assert result['W'].shape == (3, 3)
    assert result['b'].shape == (3,)
    assert result['n_samples'] == 60


def test_local_train_fedavg_reduces_loss():
    data = _make_simple_dataset(n_samples=100, seed=99)
    model = LogisticRegression(n_features=3, n_classes=3, seed=42)
    initial_loss = model.loss(data[0], data[1])
    local_train_fedavg(model, data, n_epochs=20, batch_size=16, lr=0.05, seed=42)
    final_loss = model.loss(data[0], data[1])
    assert final_loss < initial_loss


def test_local_train_fedavg_deterministic():
    data = _make_simple_dataset()
    model1 = LogisticRegression(n_features=3, n_classes=3, seed=42)
    model2 = LogisticRegression(n_features=3, n_classes=3, seed=42)
    W_init = model1.W.copy()
    b_init = model1.b.copy()
    r1 = local_train_fedavg(model1, data, n_epochs=3, batch_size=16, lr=0.01, seed=10)
    r2 = local_train_fedavg(model2, data, n_epochs=3, batch_size=16, lr=0.01, seed=10)
    assert np.allclose(r1['W'], r2['W'])
    assert np.allclose(r1['b'], r2['b'])
    assert r1['loss'] == pytest.approx(r2['loss'])
    assert not np.allclose(r1['W'], W_init)
    assert not np.allclose(r1['b'], b_init)


# ---- local_train_fedprox ----

def test_local_train_fedprox_returns_dict():
    data = _make_simple_dataset()
    model = LogisticRegression(n_features=3, n_classes=3, seed=42)
    w_global = np.zeros((3, 3))
    b_global = np.zeros(3)
    result = local_train_fedprox(model, data, n_epochs=2, batch_size=16, lr=0.01, mu=0.01, w_global=w_global, b_global=b_global, seed=0)
    assert 'W' in result
    assert 'b' in result
    assert 'n_samples' in result
    assert 'loss' in result
    assert result['W'].shape == (3, 3)
    assert result['b'].shape == (3,)
    assert result['n_samples'] == 60


def test_local_train_fedprox_reduces_loss():
    data = _make_simple_dataset(n_samples=100, seed=55)
    model = LogisticRegression(n_features=3, n_classes=3, seed=42)
    w_global = model.W.copy()
    b_global = model.b.copy()
    initial_loss = model.loss(data[0], data[1])
    local_train_fedprox(model, data, n_epochs=20, batch_size=16, lr=0.05, mu=0.01, w_global=w_global, b_global=b_global, seed=42)
    final_loss = model.loss(data[0], data[1])
    assert final_loss < initial_loss


def test_local_train_fedprox_deterministic():
    data = _make_simple_dataset()
    w_global = np.zeros((3, 3))
    b_global = np.zeros(3)
    model1 = LogisticRegression(n_features=3, n_classes=3, seed=42)
    model2 = LogisticRegression(n_features=3, n_classes=3, seed=42)
    W_init = model1.W.copy()
    b_init = model1.b.copy()
    r1 = local_train_fedprox(model1, data, n_epochs=3, batch_size=16, lr=0.01, mu=0.1, w_global=w_global, b_global=b_global, seed=5)
    r2 = local_train_fedprox(model2, data, n_epochs=3, batch_size=16, lr=0.01, mu=0.1, w_global=w_global, b_global=b_global, seed=5)
    assert np.allclose(r1['W'], r2['W'])
    assert np.allclose(r1['b'], r2['b'])
    assert r1['loss'] == pytest.approx(r2['loss'])
    assert not np.allclose(r1['W'], W_init)
    assert not np.allclose(r1['b'], b_init)


def test_local_train_fedprox_proximal_stays_closer():
    """With high mu, FedProx weights should stay closer to w_global than FedAvg."""
    data = _make_simple_dataset(n_samples=80, seed=77)
    w_global = np.random.default_rng(100).standard_normal((3, 3)) * 0.1
    b_global = np.zeros(3)
    m_fedavg = LogisticRegression(n_features=3, n_classes=3, seed=42)
    m_fedprox = LogisticRegression(n_features=3, n_classes=3, seed=42)
    m_fedavg.W = w_global.copy()
    m_fedprox.W = w_global.copy()
    m_fedavg.b = b_global.copy()
    m_fedprox.b = b_global.copy()
    r_avg = local_train_fedavg(m_fedavg, data, n_epochs=5, batch_size=16, lr=0.05, seed=1)
    r_prox = local_train_fedprox(m_fedprox, data, n_epochs=5, batch_size=16, lr=0.05, mu=1.0, w_global=w_global, b_global=b_global, seed=1)
    dist_avg = np.linalg.norm(r_avg['W'] - w_global)
    dist_prox = np.linalg.norm(r_prox['W'] - w_global)
    assert dist_prox < dist_avg


# ---- federated_round ----

def test_federated_round_fedavg():
    rng = np.random.default_rng(123)
    n_clients = 5
    n_features = 3
    n_classes = 3
    client_datasets = []
    for _ in range(n_clients):
        d = _make_simple_dataset(n_samples=50, n_features=n_features, n_classes=n_classes, seed=int(rng.integers(1000)))
        client_datasets.append(d)
    test_data = _make_simple_dataset(n_samples=30, n_features=n_features, n_classes=n_classes, seed=999)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    result = federated_round(w_global=w_global, b_global=b_global, client_datasets=client_datasets, test_data=test_data, method='fedavg', mu=0.0, n_epochs=3, batch_size=16, lr=0.01, client_fraction=1.0, dropout_rate=0.0, seed=42)
    assert isinstance(result, dict)
    assert 'w_global' in result
    assert result['w_global'].shape == (n_features, n_classes)
    assert np.allclose(w_global, np.zeros((n_features, n_classes)))


def test_federated_round_fedprox_fixed():
    rng = np.random.default_rng(200)
    n_clients = 5
    n_features = 3
    n_classes = 3
    client_datasets = []
    for _ in range(n_clients):
        d = _make_simple_dataset(n_samples=50, n_features=n_features, n_classes=n_classes, seed=int(rng.integers(1000)))
        client_datasets.append(d)
    test_data = _make_simple_dataset(n_samples=30, n_features=n_features, n_classes=n_classes, seed=888)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    result = federated_round(w_global=w_global, b_global=b_global, client_datasets=client_datasets, test_data=test_data, method='fedprox_fixed', mu=0.1, n_epochs=3, batch_size=16, lr=0.01, client_fraction=1.0, dropout_rate=0.0, seed=7)
    assert isinstance(result, dict)
    assert 'w_global' in result
    assert result['w_global'].shape == (n_features, n_classes)
    assert np.allclose(w_global, np.zeros((n_features, n_classes)))


def test_federated_round_with_dropout():
    n_clients = 6
    n_features = 3
    n_classes = 3
    client_datasets = []
    for i in range(n_clients):
        d = _make_simple_dataset(n_samples=40, n_features=n_features, n_classes=n_classes, seed=i)
        client_datasets.append(d)
    test_data = _make_simple_dataset(n_samples=20, n_features=n_features, n_classes=n_classes, seed=500)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    result = federated_round(w_global=w_global, b_global=b_global, client_datasets=client_datasets, test_data=test_data, method='fedavg', mu=0.0, n_epochs=2, batch_size=16, lr=0.01, client_fraction=1.0, dropout_rate=0.5, seed=3)
    assert result['w_global'].shape == (n_features, n_classes)
    assert np.all(np.isfinite(result['w_global']))


def test_federated_round_deterministic():
    n_clients = 4
    n_features = 2
    n_classes = 2
    client_datasets = []
    for i in range(n_clients):
        d = _make_simple_dataset(n_samples=30, n_features=n_features, n_classes=n_classes, seed=i)
        client_datasets.append(d)
    test_data = _make_simple_dataset(n_samples=20, n_features=n_features, n_classes=n_classes, seed=777)
    rng = np.random.default_rng(0)
    w_global = rng.standard_normal((n_features, n_classes)) * 0.01
    b_global = np.zeros(n_classes)
    r1 = federated_round(w_global.copy(), b_global.copy(), client_datasets, test_data, 'fedavg', 0.0, 2, 16, 0.01, 1.0, 0.0, seed=42)
    r2 = federated_round(w_global.copy(), b_global.copy(), client_datasets, test_data, 'fedavg', 0.0, 2, 16, 0.01, 1.0, 0.0, seed=42)
    assert np.allclose(r1['w_global'], r2['w_global'])


def test_federated_round_partial_participation():
    n_clients = 10
    n_features = 3
    n_classes = 3
    client_datasets = []
    for i in range(n_clients):
        d = _make_simple_dataset(n_samples=30, n_features=n_features, n_classes=n_classes, seed=i)
        client_datasets.append(d)
    test_data = _make_simple_dataset(n_samples=20, n_features=n_features, n_classes=n_classes, seed=600)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    result = federated_round(w_global=w_global, b_global=b_global, client_datasets=client_datasets, test_data=test_data, method='fedavg', mu=0.0, n_epochs=2, batch_size=16, lr=0.01, client_fraction=0.3, dropout_rate=0.0, seed=10)
    assert result['w_global'].shape == (n_features, n_classes)
    assert np.all(np.isfinite(result['w_global']))
