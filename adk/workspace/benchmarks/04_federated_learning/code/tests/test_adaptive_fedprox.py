import pytest
import torch
from adaptive_fedprox import compute_adaptive_mu, adaptive_fedprox_local_train, adaptive_fedprox_aggregate

def test_compute_adaptive_mu_empty_returns_zero():
    mu = compute_adaptive_mu([], {}, 0.1)
    assert mu == 0.0
    assert isinstance(mu, float)

def test_compute_adaptive_mu_zero_gradients_returns_zero():
    global_weights = {'weight': torch.tensor([1.0, 2.0]), 'bias': torch.tensor([0.5])}
    zero_client = {'weight': torch.tensor([0.0, 0.0]), 'bias': torch.tensor([0.0])}
    mu = compute_adaptive_mu([zero_client], global_weights, 1.0)
    assert mu == 0.0

def test_compute_adaptive_mu_nonnegative():
    gw = {'weight': torch.tensor([1.0])}
    grads = [{'weight': torch.tensor([0.3])}]
    mu = compute_adaptive_mu(grads, gw, 0.5)
    assert mu >= 0.0

def test_compute_adaptive_mu_monotone_in_beta():
    gw = {'weight': torch.tensor([1.0, 2.0])}
    client = {'weight': torch.tensor([0.5, -0.3])}
    mu_low = compute_adaptive_mu([client], gw, 0.1)
    mu_high = compute_adaptive_mu([client], gw, 1.0)
    assert mu_high > mu_low

def test_compute_adaptive_mu_monotone_in_deviation():
    gw = {'weight': torch.tensor([1.0, 2.0])}
    client_small = {'weight': torch.tensor([0.01, 0.02])}
    client_large = {'weight': torch.tensor([1.0, 2.0])}
    mu_small = compute_adaptive_mu([client_small], gw, 0.5)
    mu_large = compute_adaptive_mu([client_large], gw, 0.5)
    assert mu_large > mu_small

def test_compute_adaptive_mu_exact_value():
    gw = {'w': torch.tensor([3.0, 4.0])}
    client = {'w': torch.tensor([1.0, 0.0])}
    beta = 2.0
    expected = beta * 1.0
    mu = compute_adaptive_mu([client], gw, beta)
    assert mu == pytest.approx(expected)

def test_compute_adaptive_mu_multiple_clients_mean():
    gw = {'w': torch.tensor([1.0])}
    c1 = {'w': torch.tensor([3.0])}
    c2 = {'w': torch.tensor([0.0])}
    beta = 1.0
    expected = beta * (3.0 + 0.0) / 2
    mu = compute_adaptive_mu([c1, c2], gw, beta)
    assert mu == pytest.approx(expected)

def test_compute_adaptive_mu_multiple_param_keys():
    gw = {'w': torch.tensor([1.0, 0.0]), 'b': torch.tensor([0.0])}
    client = {'w': torch.tensor([1.0, 0.0]), 'b': torch.tensor([1.0])}
    beta = 1.0
    expected = beta * 2.0 ** 0.5
    mu = compute_adaptive_mu([client], gw, beta)
    assert mu == pytest.approx(expected)

def test_local_train_returns_correct_structure():
    X = torch.randn(10, 2)
    y = torch.randint(0, 2, (10,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    result = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 2, 42)
    assert 'weights' in result
    assert 'n_samples' in result
    assert isinstance(result['weights'], dict)
    assert set(result['weights'].keys()) == set(cw.keys())

def test_local_train_n_samples_correct():
    X = torch.randn(7, 2)
    y = torch.randint(0, 2, (7,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    result = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 2, 42)
    assert result['n_samples'] == 7

def test_local_train_empty_data():
    X = torch.randn(0, 2)
    y = torch.randint(0, 2, (0,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    result = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 2, 42)
    assert result['n_samples'] == 0
    for key in cw:
        assert torch.equal(result['weights'][key], cw[key])

def test_local_train_deterministic():
    X = torch.randn(10, 2)
    y = torch.randint(0, 2, (10,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    r1 = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 3, 123)
    r2 = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 3, 123)
    for key in r1['weights']:
        assert torch.equal(r1['weights'][key], r2['weights'][key])

def test_local_train_different_seed_gives_different_weights():
    torch.manual_seed(0)
    X = torch.randn(20, 2)
    y = torch.randint(0, 2, (20,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.zeros(2, 2), 'bias': torch.zeros(2)}
    r1 = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 5, 42)
    r2 = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 5, 42)
    r3 = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 5, 999)
    for key in r1['weights']:
        assert torch.equal(r1['weights'][key], r2['weights'][key])
    assert any((not torch.equal(r1['weights'][k], r3['weights'][k]) for k in r1['weights']))

def test_local_train_weights_are_tensors():
    X = torch.randn(10, 2)
    y = torch.randint(0, 2, (10,))
    cw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    gw = {'weight': torch.randn(2, 2), 'bias': torch.randn(2)}
    result = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 2, 42)
    for key in result['weights']:
        assert isinstance(result['weights'][key], torch.Tensor)

def test_local_train_weights_same_shape():
    X = torch.randn(10, 3)
    y = torch.randint(0, 3, (10,))
    cw = {'weight': torch.randn(3, 3), 'bias': torch.randn(3)}
    gw = {'weight': torch.randn(3, 3), 'bias': torch.randn(3)}
    result = adaptive_fedprox_local_train(X, y, cw, gw, 0.1, 0.01, 2, 42)
    for key in cw:
        assert result['weights'][key].shape == cw[key].shape

def test_local_train_beta_increases_regularity():
    """Higher beta should yield stronger proximal penalty, keeping weights closer to global."""
    X = torch.randn(30, 2)
    y = torch.randint(0, 2, (30,))
    cw = {'weight': torch.zeros(2, 2), 'bias': torch.zeros(2)}
    gw = {'weight': torch.ones(2, 2) * 5.0, 'bias': torch.ones(2) * 5.0}
    low = adaptive_fedprox_local_train(X, y, cw, gw, 0.001, 0.01, 3, 7)
    high = adaptive_fedprox_local_train(X, y, cw, gw, 10.0, 0.01, 3, 7)
    dist_low = sum(((low['weights'][k] - gw[k]).norm().item() for k in gw))
    dist_high = sum(((high['weights'][k] - gw[k]).norm().item() for k in gw))
    assert dist_high < dist_low

def test_aggregate_empty():
    result = adaptive_fedprox_aggregate([], [])
    assert result == {}

def test_aggregate_single_client():
    w = {'weight': torch.tensor([2.0, 4.0]), 'bias': torch.tensor([1.0])}
    result = adaptive_fedprox_aggregate([w], [5])
    for key in w:
        assert torch.allclose(result[key], w[key])

def test_aggregate_weighted_average():
    w1 = {'weight': torch.tensor([1.0, 0.0]), 'bias': torch.tensor([2.0])}
    w2 = {'weight': torch.tensor([3.0, 4.0]), 'bias': torch.tensor([0.0])}
    counts = [1, 3]
    result = adaptive_fedprox_aggregate([w1, w2], counts)
    expected_w = torch.tensor([0.25 * 1.0 + 0.75 * 3.0, 0.25 * 0.0 + 0.75 * 4.0])
    expected_b = torch.tensor([0.25 * 2.0 + 0.75 * 0.0])
    assert torch.allclose(result['weight'], expected_w)
    assert torch.allclose(result['bias'], expected_b)

def test_aggregate_zero_counts_uniform():
    w1 = {'weight': torch.tensor([1.0]), 'bias': torch.tensor([0.0])}
    w2 = {'weight': torch.tensor([3.0]), 'bias': torch.tensor([2.0])}
    result = adaptive_fedprox_aggregate([w1, w2], [0, 0])
    assert torch.allclose(result['weight'], torch.tensor([2.0]))
    assert torch.allclose(result['bias'], torch.tensor([1.0]))

def test_aggregate_length_mismatch():
    w1 = {'weight': torch.tensor([1.0])}
    with pytest.raises(ValueError):
        adaptive_fedprox_aggregate([w1], [1, 2])

def test_aggregate_result_keys_match_clients():
    w1 = {'weight': torch.tensor([1.0]), 'bias': torch.tensor([0.0])}
    w2 = {'weight': torch.tensor([2.0]), 'bias': torch.tensor([1.0])}
    result = adaptive_fedprox_aggregate([w1, w2], [3, 7])
    assert set(result.keys()) == set(w1.keys())

def test_aggregate_three_clients():
    w1 = {'weight': torch.tensor([1.0]), 'bias': torch.tensor([0.0])}
    w2 = {'weight': torch.tensor([2.0]), 'bias': torch.tensor([1.0])}
    w3 = {'weight': torch.tensor([3.0]), 'bias': torch.tensor([2.0])}
    counts = [1, 1, 2]
    result = adaptive_fedprox_aggregate([w1, w2, w3], counts)
    N = 4.0
    exp_w = 1 / 4 * 1.0 + 1 / 4 * 2.0 + 2 / 4 * 3.0
    exp_b = 1 / 4 * 0.0 + 1 / 4 * 1.0 + 2 / 4 * 2.0
    assert torch.allclose(result['weight'], torch.tensor([exp_w]))
    assert torch.allclose(result['bias'], torch.tensor([exp_b]))
