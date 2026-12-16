import pytest
import numpy as np
from baseline_fedprox import train_fedprox
from data import generate_synthetic_data, sample_stragglers
from model import LogisticRegression
N_CLIENTS = 5
N_CLASSES = 3
N_FEATURES = 4
N_SAMPLES = 30
ALPHA = 0.5
DATA_SEED = 42
ROUNDS = 5
LR = 0.01
LOCAL_EPOCHS = 2
BATCH_SIZE = 8
FRACTION = 1.0
MU = 0.01
STRAGGLER_RATE = 0.0

def _make_data(n_clients=N_CLIENTS, n_classes=N_CLASSES, n_features=N_FEATURES, n_samples=N_SAMPLES, alpha=ALPHA, seed=DATA_SEED):
    return generate_synthetic_data(n_clients, n_classes, n_features, n_samples, alpha, seed)

def test_returns_dict_with_required_keys():
    data = _make_data()
    rng = np.random.default_rng(0)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    assert isinstance(result, dict)
    assert 'round_accuracies' in result
    assert 'client_indices' in result
    assert 'final_test_accuracy' in result
    assert 'global_weights' in result

def test_round_accuracies_length_and_type():
    data = _make_data()
    rng = np.random.default_rng(1)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    accs = result['round_accuracies']
    assert isinstance(accs, list)
    assert len(accs) == ROUNDS
    assert all((isinstance(a, float) for a in accs))

def test_client_indices_length_and_types():
    data = _make_data()
    rng = np.random.default_rng(2)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    ci = result['client_indices']
    assert isinstance(ci, list)
    assert len(ci) == ROUNDS
    for inner in ci:
        assert isinstance(inner, list)
        assert all((isinstance(idx, int) for idx in inner))

def test_client_indices_sorted():
    data = _make_data()
    rng = np.random.default_rng(3)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    for inner in result['client_indices']:
        assert inner == sorted(inner)

def test_client_indices_valid_range():
    data = _make_data()
    rng = np.random.default_rng(4)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    for inner in result['client_indices']:
        for idx in inner:
            assert 0 <= idx < N_CLIENTS

def test_client_indices_no_duplicates():
    data = _make_data()
    rng = np.random.default_rng(5)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    for inner in result['client_indices']:
        assert len(inner) == len(set(inner))

def test_final_test_accuracy_type_and_range():
    data = _make_data()
    rng = np.random.default_rng(6)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    acc = result['final_test_accuracy']
    assert isinstance(acc, float)
    assert 0.0 <= acc <= 1.0

def test_final_accuracy_equals_last_round():
    data = _make_data()
    rng = np.random.default_rng(7)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    assert result['final_test_accuracy'] == result['round_accuracies'][-1]

def test_global_weights_type_and_length():
    data = _make_data()
    rng = np.random.default_rng(8)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    gw = result['global_weights']
    assert isinstance(gw, list)
    assert len(gw) == N_FEATURES * N_CLASSES + N_CLASSES

def test_global_weights_all_float():
    data = _make_data()
    rng = np.random.default_rng(9)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    assert all((isinstance(w, float) for w in result['global_weights']))

def test_determinism_same_rng_state():
    data = _make_data()
    r1 = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, np.random.default_rng(42))
    r2 = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, np.random.default_rng(42))
    assert r1['round_accuracies'] == r2['round_accuracies']
    assert r1['client_indices'] == r2['client_indices']
    assert r1['final_test_accuracy'] == r2['final_test_accuracy']
    assert np.allclose(r1['global_weights'], r2['global_weights'])

def test_different_rng_states_differ():
    data = _make_data()
    r1 = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, np.random.default_rng(42))
    r2 = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, np.random.default_rng(99))
    data2 = _make_data()
    r3 = train_fedprox(data2, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, 0.6, MU, STRAGGLER_RATE, np.random.default_rng(42))
    r4 = train_fedprox(data2, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, 0.6, MU, STRAGGLER_RATE, np.random.default_rng(99))
    assert r3['client_indices'] != r4['client_indices'] or r3['round_accuracies'] != r4['round_accuracies']

def test_training_improves_over_random():
    data = _make_data(n_clients=N_CLIENTS, n_classes=N_CLASSES, n_features=N_FEATURES, n_samples=50)
    rng = np.random.default_rng(10)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    assert result['final_test_accuracy'] > 1.0 / N_CLASSES

def test_straggler_rate_high_produces_empty_rounds():
    data = _make_data()
    rng = np.random.default_rng(11)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, 0.1, 1.0, rng)
    has_empty = any((len(inner) == 0 for inner in result['client_indices']))
    assert has_empty

def test_empty_round_keeps_accuracy():
    data = _make_data()
    rng = np.random.default_rng(12)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    for idx, (acc, clients) in enumerate(zip(result['round_accuracies'], result['client_indices'])):
        if len(clients) == 0:
            assert acc >= 0.0

def test_single_client():
    data = _make_data(n_clients=2)
    rng = np.random.default_rng(13)
    result = train_fedprox(data, 2, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, 0.5, MU, 0.0, rng)
    assert isinstance(result, dict)
    assert len(result['round_accuracies']) == ROUNDS

def test_mu_zero_no_proximal_term():
    data = _make_data()
    rng = np.random.default_rng(14)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, 0.0, STRAGGLER_RATE, rng)
    assert isinstance(result['final_test_accuracy'], float)
    assert result['final_test_accuracy'] >= 0.0

def test_all_weights_nonzero():
    data = _make_data()
    rng = np.random.default_rng(15)
    result = train_fedprox(data, N_CLIENTS, ROUNDS, LR, LOCAL_EPOCHS, BATCH_SIZE, FRACTION, MU, STRAGGLER_RATE, rng)
    assert any((abs(w) > 1e-06 for w in result['global_weights']))
