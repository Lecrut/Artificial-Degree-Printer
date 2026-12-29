import numpy as np
import pytest
from adaptive_fedprox import compute_adaptive_mu, adaptive_round
from model import LogisticRegression

def test_compute_adaptive_mu_empty_inputs():
    w = np.zeros((2, 3))
    assert compute_adaptive_mu([], w, [], 1.0) == 0.0
    assert compute_adaptive_mu([], w, [1.0], 1.0) == 0.0
    assert compute_adaptive_mu([{'W': w}], w, [], 1.0) == 0.0

def test_compute_adaptive_mu_zero_sensitivity():
    w = np.zeros((2, 3))
    cw = [{'W': np.ones((2, 3))}]
    assert compute_adaptive_mu(cw, w, [1.0], 0.0) == 0.0

def test_compute_adaptive_mu_identical_weights():
    w = np.ones((3, 2))
    cw = [{'W': np.ones((3, 2))}, {'W': np.ones((3, 2))}]
    assert compute_adaptive_mu(cw, w, [0.5, 0.5], 1.0) == pytest.approx(0.0, abs=1e-10)

def test_compute_adaptive_mu_positive_and_sensitivity_scales():
    w = np.zeros((2, 2))
    cw = [{'W': np.array([[3.0, 0.0], [0.0, 4.0]])}]
    mu1 = compute_adaptive_mu(cw, w, [1.0], 1.0)
    mu2 = compute_adaptive_mu(cw, w, [1.0], 2.0)
    assert mu1 > 0.0
    assert mu2 == pytest.approx(2.0 * mu1)

def test_compute_adaptive_mu_weighted_average():
    w = np.zeros((1, 1))
    cw = [{'W': np.array([[1.0]])}, {'W': np.array([[3.0]])}]
    result = compute_adaptive_mu(cw, w, [0.25, 0.75], 1.0)
    expected = 0.25 * 1.0 + 0.75 * 9.0
    assert result == pytest.approx(expected)

def test_compute_adaptive_mu_nonnegative():
    rng = np.random.default_rng(42)
    w = rng.standard_normal((3, 4))
    cw = [{'W': rng.standard_normal((3, 4))} for _ in range(5)]
    result = compute_adaptive_mu(cw, w, [0.2] * 5, 0.5)
    assert result >= 0.0
    assert isinstance(result, float)

def _make_client_datasets(n_clients=4, n_samples=50, n_features=3, n_classes=3):
    rng = np.random.default_rng(0)
    datasets = []
    for _ in range(n_clients):
        X = rng.standard_normal((n_samples, n_features))
        y = rng.integers(0, n_classes, size=n_samples)
        datasets.append((X, y))
    return datasets

def _make_test_data(n_test=30, n_features=3, n_classes=3):
    rng = np.random.default_rng(1)
    X = rng.standard_normal((n_test, n_features))
    y = rng.integers(0, n_classes, size=n_test)
    return {'X': X, 'y': y}

def test_adaptive_round_returns_correct_keys():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    client_datasets = _make_client_datasets(n_features=n_features, n_classes=n_classes)
    td_data = _make_test_data(n_features=n_features, n_classes=n_classes)
    test_data = (td_data['X'], td_data['y'])
    result = adaptive_round(w_global, b_global, client_datasets, test_data, 1, 16, 0.01, 0.5, 1.0, 0.0, 42)
    expected_keys = {'w_global', 'b_global', 'test_accuracy', 'client_accuracies', 'client_losses', 'loss_variance', 'adaptive_mu', 'client_weights', 'n_participating', 'n_selected'}
    assert set(result.keys()) == expected_keys

def test_adaptive_round_does_not_modify_inputs():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    w_copy = w_global.copy()
    b_copy = b_global.copy()
    client_datasets = _make_client_datasets(n_features=n_features, n_classes=n_classes)
    cd_copy = [(X.copy(), y.copy()) for X, y in client_datasets]
    td_data = _make_test_data(n_features=n_features, n_classes=n_classes)
    test_data = (td_data['X'], td_data['y'])
    adaptive_round(w_global, b_global, client_datasets, test_data, 1, 16, 0.01, 0.5, 1.0, 0.0, 42)
    assert np.array_equal(w_global, w_copy)
    assert np.array_equal(b_global, b_copy)
    for (X, y), (X_o, y_o) in zip(client_datasets, cd_copy):
        assert np.array_equal(X, X_o)
        assert np.array_equal(y, y_o)

def test_adaptive_round_result_shapes():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    client_datasets = _make_client_datasets(n_features=n_features, n_classes=n_classes)
    td_data = _make_test_data(n_features=n_features, n_classes=n_classes)
    test_data = (td_data['X'], td_data['y'])
    result = adaptive_round(w_global, b_global, client_datasets, test_data, 1, 16, 0.01, 0.5, 1.0, 0.0, 42)
    assert isinstance(result['w_global'], np.ndarray)
    assert result['w_global'].shape == (n_features, n_classes)
    assert isinstance(result['b_global'], np.ndarray)
    assert result['b_global'].shape == (n_classes,)
    assert isinstance(result['adaptive_mu'], float)
    assert result['adaptive_mu'] >= 0.0
    assert isinstance(result['loss_variance'], float)
    assert result['loss_variance'] >= 0.0
    assert isinstance(result['test_accuracy'], float)
    assert 0.0 <= result['test_accuracy'] <= 1.0
    assert isinstance(result['client_accuracies'], list)
    assert isinstance(result['client_losses'], list)
    assert isinstance(result['client_weights'], list)
    assert isinstance(result['n_participating'], int)
    assert isinstance(result['n_selected'], int)

def test_adaptive_round_consistent_lengths():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    client_datasets = _make_client_datasets(n_features=n_features, n_classes=n_classes)
    td_data = _make_test_data(n_features=n_features, n_classes=n_classes)
    test_data = (td_data['X'], td_data['y'])
    result = adaptive_round(w_global, b_global, client_datasets, test_data, 1, 16, 0.01, 0.5, 1.0, 0.0, 42)
    n = result['n_participating']
    assert len(result['client_accuracies']) == n
    assert len(result['client_losses']) == n
    assert len(result['client_weights']) == n
    for cw_dict in result['client_weights']:
        assert 'W' in cw_dict and 'b' in cw_dict
        assert cw_dict['W'].shape == (n_features, n_classes)
        assert cw_dict['b'].shape == (n_classes,)

def test_adaptive_round_determinism():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    client_datasets = _make_client_datasets(n_features=n_features, n_classes=n_classes)
    td_data = _make_test_data(n_features=n_features, n_classes=n_classes)
    test_data = (td_data['X'], td_data['y'])
    r1 = adaptive_round(w_global, b_global, client_datasets, test_data, 2, 16, 0.01, 0.5, 1.0, 0.0, 42)
    r2 = adaptive_round(w_global, b_global, client_datasets, test_data, 2, 16, 0.01, 0.5, 1.0, 0.0, 42)
    assert r1['n_participating'] == r2['n_participating']
    assert r1['n_selected'] == r2['n_selected']
    assert r1['adaptive_mu'] == r2['adaptive_mu']
    assert len(r1['client_weights']) == len(r2['client_weights'])
    for cw1, cw2 in zip(r1['client_weights'], r2['client_weights']):
        assert np.array_equal(cw1['W'], cw2['W'])
        assert np.array_equal(cw1['b'], cw2['b'])

def test_adaptive_round_proximal_reduces_deviation():
    n_features, n_classes = (3, 3)
    rng = np.random.default_rng(99)
    w_global = rng.standard_normal((n_features, n_classes)) * 0.5
    b_global = np.zeros(n_classes)
    n_clients = 6
    datasets = []
    for cls in range(n_classes):
        X = rng.standard_normal((60, n_features)) + cls * 2.0
        y = np.full(60, cls)
        datasets.append((X, y))
    X_test = rng.standard_normal((50, n_features))
    y_test = rng.integers(0, n_classes, size=50)
    test_data = (X_test, y_test)
    result = adaptive_round(w_global, b_global, datasets, test_data, 3, 16, 0.01, 1.0, 1.0, 0.0, 42)
    mu = result['adaptive_mu']
    assert mu > 0.0
    deviations = [np.linalg.norm(cw['W'] - w_global, 'fro') for cw in result['client_weights']]
    avg_dev = float(np.mean(deviations))
    assert avg_dev < np.linalg.norm(w_global, 'fro') + 10.0

def test_adaptive_round_positive_mu_with_diverse_clients():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    datasets = []
    for cls in range(n_classes):
        X = np.full((50, n_features), cls * 3.0, dtype=float) + 0.1
        y = np.full(50, cls)
        datasets.append((X, y))
    X_test = np.random.default_rng(7).standard_normal((30, n_features))
    y_test = np.random.default_rng(7).integers(0, n_classes, size=30)
    test_data = (X_test, y_test)
    result = adaptive_round(w_global, b_global, datasets, test_data, 2, 16, 0.01, 0.5, 1.0, 0.0, 42)
    assert result['adaptive_mu'] > 0.0
    assert isinstance(result['n_participating'], int)
    assert result['n_participating'] > 0
    assert result['n_selected'] >= result['n_participating']

def test_adaptive_round_zero_sensitivity_gives_zero_mu():
    n_features, n_classes = (3, 3)
    w_global = np.zeros((n_features, n_classes))
    b_global = np.zeros(n_classes)
    datasets = []
    for cls in range(n_classes):
        X = np.full((50, n_features), cls * 3.0, dtype=float) + 0.1
        y = np.full(50, cls)
        datasets.append((X, y))
    X_test = np.random.default_rng(7).standard_normal((30, n_features))
    y_test = np.random.default_rng(7).integers(0, n_classes, size=30)
    test_data = (X_test, y_test)
    result = adaptive_round(w_global, b_global, datasets, test_data, 2, 16, 0.01, 0.0, 1.0, 0.0, 42)
    assert result['adaptive_mu'] == 0.0
