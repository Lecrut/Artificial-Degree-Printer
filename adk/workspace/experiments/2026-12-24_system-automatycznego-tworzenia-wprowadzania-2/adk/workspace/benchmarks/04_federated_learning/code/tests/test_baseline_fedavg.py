import numpy as np
import pytest
from baseline_fedavg import train_fedavg
from model import LogisticRegression

def _make_synthetic_data(n_clients=4, n_classes=2, n_features=3, n_train=30, n_test=15, seed=42):
    """Generate simple synthetic data for testing.

    Returns:
        tuple: (train_X, train_y, test_X, test_y) as lists of arrays per client.
    """
    rng = np.random.default_rng(seed)
    train_X, train_y, test_X, test_y = ([], [], [], [])
    for _ in range(n_clients):
        X_train = rng.standard_normal((n_train, n_features))
        y_train = rng.integers(0, n_classes, size=n_train)
        X_test = rng.standard_normal((n_test, n_features))
        y_test = rng.integers(0, n_classes, size=n_test)
        train_X.append(X_train)
        train_y.append(y_train)
        test_X.append(X_test)
        test_y.append(y_test)
    return (train_X, train_y, test_X, test_y)

def test_return_type_is_dict():
    """train_fedavg returns a dict with the expected keys."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(0)
    result = train_fedavg(data=data, n_clients=1, rounds=2, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert isinstance(result, dict)
    assert 'round_accuracies' in result
    assert 'final_test_accuracy' in result
    assert 'final_weights' in result

def test_round_accuracies_length():
    """round_accuracies has exactly 'rounds' elements."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(1)
    rounds = 5
    result = train_fedavg(data=data, n_clients=1, rounds=rounds, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert len(result['round_accuracies']) == rounds

def test_round_accuracies_are_floats():
    """Each element of round_accuracies is a float."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(2)
    result = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    for acc in result['round_accuracies']:
        assert isinstance(acc, float)
        assert 0.0 <= acc <= 1.0

def test_final_test_accuracy_equals_last_round():
    """final_test_accuracy equals the last element of round_accuracies when rounds > 0."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(3)
    result = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert result['final_test_accuracy'] == result['round_accuracies'][-1]

def test_zero_rounds_edge_case():
    """When rounds=0, round_accuracies is empty and final_test_accuracy is 0.0."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(4)
    result = train_fedavg(data=data, n_clients=1, rounds=0, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert result['round_accuracies'] == []
    assert result['final_test_accuracy'] == 0.0

def test_determinism_with_same_seed():
    """Two calls with same rng state produce identical results."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng1 = np.random.default_rng(100)
    r1 = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.1, rng=rng1)
    rng2 = np.random.default_rng(100)
    r2 = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.1, rng=rng2)
    assert r1['round_accuracies'] == r2['round_accuracies']
    assert r1['final_test_accuracy'] == r2['final_test_accuracy']
    assert np.array_equal(np.array(r1['final_weights']), np.array(r2['final_weights']))

def test_final_weights_not_all_zero():
    """After training rounds, weights are non-zero (learning occurred)."""
    n_clients = 1
    n_features = 3
    n_samples = 10
    n_test = 5
    rng_data = np.random.default_rng(42)
    train_X, train_y, test_X, test_y = ([], [], [], [])
    for _ in range(n_clients):
        X0 = rng_data.standard_normal((n_samples // 2, n_features)) - 3.0
        y0 = np.zeros(n_samples // 2, dtype=int)
        X1 = rng_data.standard_normal((n_samples - n_samples // 2, n_features)) + 3.0
        y1 = np.ones(n_samples - n_samples // 2, dtype=int)
        train_X.append(np.vstack([X0, X1]))
        train_y.append(np.concatenate([y0, y1]))
        Xt0 = rng_data.standard_normal((n_test // 2, n_features)) - 3.0
        yt0 = np.zeros(n_test // 2, dtype=int)
        Xt1 = rng_data.standard_normal((n_test - n_test // 2, n_features)) + 3.0
        yt1 = np.ones(n_test - n_test // 2, dtype=int)
        test_X.append(np.vstack([Xt0, Xt1]))
        test_y.append(np.concatenate([yt0, yt1]))
    data = (train_X, train_y, test_X, test_y)
    rng = np.random.default_rng(5)
    result = train_fedavg(data=data, n_clients=n_clients, rounds=5, lr=0.1, local_epochs=2, batch_size=4, fraction=1.0, straggler_rate=0.0, rng=rng)
    weights = np.array(result['final_weights'])
    assert not np.allclose(weights, 0.0)

def test_accuracy_in_valid_range():
    """final_test_accuracy is between 0 and 1 (inclusive)."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(6)
    result = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert 0.0 <= result['final_test_accuracy'] <= 1.0

def test_full_participation_fraction_one():
    """With fraction=1.0 and straggler_rate=0.0, training runs and returns valid results."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(7)
    result = train_fedavg(data=data, n_clients=1, rounds=2, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert isinstance(result['round_accuracies'], list)
    assert len(result['round_accuracies']) == 2

def test_straggler_rate_produces_valid_results():
    """With straggler_rate=0.5, training completes and returns valid structure."""
    data = _make_synthetic_data(n_clients=1, n_train=1, n_test=1)
    rng = np.random.default_rng(8)
    result = train_fedavg(data=data, n_clients=1, rounds=3, lr=0.01, local_epochs=1, batch_size=8, fraction=1.0, straggler_rate=0.5, rng=rng)
    assert len(result['round_accuracies']) == 3
    assert 0.0 <= result['final_test_accuracy'] <= 1.0

def test_learning_improves_accuracy():
    """With enough rounds on separable data, accuracy improves (positive test)."""
    n_clients = 3
    n_features = 2
    n_samples = 2
    n_test = 2
    rng_data = np.random.default_rng(42)
    train_X, train_y, test_X, test_y = ([], [], [], [])
    for _ in range(n_clients):
        X0 = rng_data.standard_normal((1, n_features)) - 3.0
        y0 = np.zeros(1, dtype=int)
        X1 = rng_data.standard_normal((1, n_features)) + 3.0
        y1 = np.ones(1, dtype=int)
        train_X.append(np.vstack([X0, X1]))
        train_y.append(np.concatenate([y0, y1]))
        Xt0 = rng_data.standard_normal((1, n_features)) - 3.0
        yt0 = np.zeros(1, dtype=int)
        Xt1 = rng_data.standard_normal((1, n_features)) + 3.0
        yt1 = np.ones(1, dtype=int)
        test_X.append(np.vstack([Xt0, Xt1]))
        test_y.append(np.concatenate([yt0, yt1]))
    data = (train_X, train_y, test_X, test_y)
    rng = np.random.default_rng(77)
    result = train_fedavg(data=data, n_clients=n_clients, rounds=10, lr=0.1, local_epochs=3, batch_size=2, fraction=1.0, straggler_rate=0.0, rng=rng)
    assert result['final_test_accuracy'] > 0.6
