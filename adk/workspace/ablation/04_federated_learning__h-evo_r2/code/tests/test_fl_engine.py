import numpy as np
import pytest
from fl_engine import run_federation
from local_model import WEIGHTS_ROWS, WEIGHTS_COLS

def test_determinism_same_seed():
    """Two calls with identical seed and data must produce identical results."""
    rng = np.random.RandomState(42)
    X1 = rng.randn(30, WEIGHTS_ROWS)
    y1 = rng.randint(0, WEIGHTS_COLS, 30)
    X2 = rng.randn(25, WEIGHTS_ROWS)
    y2 = rng.randint(0, WEIGHTS_COLS, 25)
    client_data = [(X1, y1), (X2, y2)]
    X_te = rng.randn(20, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 20)
    r1 = run_federation(0.01, client_data, X_te, y_te, seed=7)
    r2 = run_federation(0.01, client_data, X_te, y_te, seed=7)
    assert np.allclose(np.array(r1['test_accuracies'], dtype=float), np.array(r2['test_accuracies'], dtype=float))
    assert np.allclose(r1['final_weights'], r2['final_weights'])

def test_return_structure_and_types():
    """Result is a dict with exactly 'method', 'test_accuracies' and 'final_weights'."""
    rng = np.random.RandomState(123)
    X = rng.randn(40, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 40)
    client_data = [(X, y)]
    X_te = rng.randn(20, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 20)
    result = run_federation(0.0, client_data, X_te, y_te, seed=1)
    assert isinstance(result, dict)
    assert set(result.keys()) == {'method', 'test_accuracies', 'final_weights'}
    assert isinstance(result['method'], str)
    assert isinstance(result['test_accuracies'], list)
    assert all((isinstance(v, (int, float)) for v in result['test_accuracies']))
    assert isinstance(result['final_weights'], np.ndarray)

def test_accuracies_range():
    """Every accuracy value lies in [0.0, 1.0]."""
    rng = np.random.RandomState(55)
    X = rng.randn(50, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 50)
    client_data = [(X, y), (X[:25], y[:25])]
    X_te = rng.randn(30, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 30)
    result = run_federation(0.05, client_data, X_te, y_te, seed=99)
    for acc in result['test_accuracies']:
        acc_val = float(acc)
        assert 0.0 <= acc_val <= 1.0

def test_final_weights_shape():
    """final_weights has shape (WEIGHTS_ROWS, WEIGHTS_COLS)."""
    rng = np.random.RandomState(77)
    X = rng.randn(60, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 60)
    client_data = [(X, y)]
    X_te = rng.randn(20, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 20)
    result = run_federation(0.01, client_data, X_te, y_te, seed=3)
    assert result['final_weights'].shape == (WEIGHTS_ROWS, WEIGHTS_COLS)

def test_learning_with_mu():
    """With linearly-separable data and mu>0, later-round accuracy exceeds initial accuracy."""
    rng = np.random.RandomState(10)
    n_samples = 200
    X = rng.randn(n_samples, WEIGHTS_ROWS)
    true_w = np.zeros(WEIGHTS_ROWS)
    true_w[0] = 2.0
    true_w[1] = -1.5
    logits = X @ true_w
    y = (logits > 0).astype(int)
    n_test = 100
    X_te = rng.randn(n_test, WEIGHTS_ROWS)
    y_te = (X_te @ true_w > 0).astype(int)
    client_data = [(X[:100], y[:100]), (X[100:], y[100:])]
    result = run_federation(0.01, client_data, X_te, y_te, seed=42)
    accs = [float(a) for a in result['test_accuracies']]
    assert accs[-1] > accs[0], f'Expected improvement: last={accs[-1]:.4f}, first={accs[0]:.4f}'
    assert accs[-1] > 0.7, f'Expected high final accuracy, got {accs[-1]:.4f}'

def test_different_seed_different_result():
    """Different seeds produce different simulations (not identical)."""
    rng = np.random.RandomState(200)
    X = rng.randn(100, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 100)
    client_data = [(X[:50], y[:50]), (X[50:], y[50:])]
    X_te = rng.randn(40, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 40)
    r1 = run_federation(0.01, client_data, X_te, y_te, seed=100)
    r2 = run_federation(0.01, client_data, X_te, y_te, seed=200)
    w1 = r1['final_weights']
    w2 = r2['final_weights']
    accs1 = np.array(r1['test_accuracies'], dtype=float)
    accs2 = np.array(r2['test_accuracies'], dtype=float)
    weights_differ = not np.allclose(w1, w2)
    accs_differ = not np.allclose(accs1, accs2)
    assert weights_differ or accs_differ, 'Different seeds should yield different results'

def test_method_fedavg_when_mu_zero():
    """method is 'fedavg' when mu_value is 0."""
    rng = np.random.RandomState(300)
    X = rng.randn(40, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 40)
    client_data = [(X, y)]
    X_te = rng.randn(20, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 20)
    result = run_federation(0.0, client_data, X_te, y_te, seed=11)
    assert result['method'] == 'fedavg'

def test_method_fedprox_fixed_when_mu_positive():
    """method is 'fedprox_fixed' when mu_value > 0."""
    rng = np.random.RandomState(301)
    X = rng.randn(40, WEIGHTS_ROWS)
    y = rng.randint(0, WEIGHTS_COLS, 40)
    client_data = [(X, y)]
    X_te = rng.randn(20, WEIGHTS_ROWS)
    y_te = rng.randint(0, WEIGHTS_COLS, 20)
    result = run_federation(0.1, client_data, X_te, y_te, seed=12)
    assert result['method'] == 'fedprox_fixed'

def test_learning_without_mu():
    """With linearly-separable data and mu=0 (FedAvg), accuracy still improves over rounds."""
    rng = np.random.RandomState(11)
    n_samples = 200
    X = rng.randn(n_samples, WEIGHTS_ROWS)
    true_w = np.zeros(WEIGHTS_ROWS)
    true_w[0] = 2.0
    true_w[1] = -1.5
    logits = X @ true_w
    y = (logits > 0).astype(int)
    n_test = 100
    X_te = rng.randn(n_test, WEIGHTS_ROWS)
    y_te = (X_te @ true_w > 0).astype(int)
    client_data = [(X[:100], y[:100]), (X[100:], y[100:])]
    result = run_federation(0.0, client_data, X_te, y_te, seed=43)
    accs = [float(a) for a in result['test_accuracies']]
    assert max(accs) > accs[0], f'FedAvg should learn: best={max(accs):.4f}, first={accs[0]:.4f}'
    assert accs[-1] > 0.7, f'FedAvg should reach high accuracy, got {accs[-1]:.4f}'
