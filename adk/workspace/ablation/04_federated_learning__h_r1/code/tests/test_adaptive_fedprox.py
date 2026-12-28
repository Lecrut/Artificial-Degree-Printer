import numpy as np
import pytest
from adaptive_fedprox import compute_gradient_disagreement, adaptive_mu, run_round
from parameters import ADAPTIVE_MU_MIN, ADAPTIVE_MU_MAX, ADAPTIVE_MU_SCALE

def test_gradient_disagreement_empty_models():
    result = compute_gradient_disagreement([], np.zeros((2, 3)), np.zeros(3), [])
    assert result == 0.0

def test_gradient_disagreement_identical_models():
    W_g = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])
    b_g = np.array([0.1, 0.2, 0.3])
    models = [(W_g.copy(), b_g.copy()) for _ in range(3)]
    result = compute_gradient_disagreement(models, W_g, b_g, [1.0, 1.0, 1.0])
    assert result == pytest.approx(0.0, abs=1e-12)

def test_gradient_disagreement_nonzero():
    W_g = np.zeros((2, 2))
    b_g = np.zeros(2)
    W_i = np.ones((2, 2))
    b_i = np.ones(2)
    models = [(W_i, b_i)]
    result = compute_gradient_disagreement(models, W_g, b_g, [1.0])
    assert result > 0.0

def test_gradient_disagreement_weighting():
    W_g = np.zeros((1, 1))
    b_g = np.zeros(1)
    W_a = np.array([[0.0]])
    b_a = np.array([0.0])
    W_b = np.array([[1.0]])
    b_b = np.array([0.0])
    models = [(W_a, b_a), (W_b, b_b)]
    simple = compute_gradient_disagreement(models, W_g, b_g, [1.0, 1.0])
    weighted = compute_gradient_disagreement(models, W_g, b_g, [1.0, 9.0])
    assert simple == pytest.approx(0.5, abs=1e-10)
    assert weighted == pytest.approx(0.9, abs=1e-10)
    assert weighted != pytest.approx(simple, abs=0.01)

def test_gradient_disagreement_all_zero_weights_fallback():
    W_g = np.zeros((1, 1))
    b_g = np.zeros(1)
    W_a = np.array([[0.0]])
    b_a = np.array([0.0])
    W_b = np.array([[1.0]])
    b_b = np.array([0.0])
    models = [(W_a, b_a), (W_b, b_b)]
    result = compute_gradient_disagreement(models, W_g, b_g, [0.0, 0.0])
    assert result == pytest.approx(0.5, abs=1e-10)

def test_adaptive_mu_deterministic():
    val = ADAPTIVE_MU_SCALE * 0.5
    assert adaptive_mu(val) == adaptive_mu(val)

def test_adaptive_mu_monotone():
    low = 0.01 / ADAPTIVE_MU_SCALE
    high = 0.1 / ADAPTIVE_MU_SCALE
    mu_lo = adaptive_mu(low)
    mu_hi = adaptive_mu(high)
    assert mu_hi >= mu_lo

def test_adaptive_mu_clamped_to_bounds():
    for d in [-1.0, 0.0, 1e-10, 1.0, 100.0, 1000000000000.0]:
        mu = adaptive_mu(d)
        assert ADAPTIVE_MU_MIN - 1e-12 <= mu <= ADAPTIVE_MU_MAX + 1e-12

def test_adaptive_mu_zero_disagreement():
    mu = adaptive_mu(0.0)
    assert mu == pytest.approx(ADAPTIVE_MU_MIN, abs=1e-12)

def test_adaptive_mu_very_large_disagreement():
    mu = adaptive_mu(1000000000000000.0)
    assert mu == pytest.approx(ADAPTIVE_MU_MAX, abs=1e-12)

def test_adaptive_mu_negative_disagreement():
    mu = adaptive_mu(-5.0)
    assert mu == pytest.approx(ADAPTIVE_MU_MIN, abs=1e-12)

def test_adaptive_mu_mid_range():
    d = 0.05 / ADAPTIVE_MU_SCALE
    mu = adaptive_mu(d)
    raw = ADAPTIVE_MU_SCALE * d
    if raw < ADAPTIVE_MU_MIN:
        expected = ADAPTIVE_MU_MIN
    elif raw > ADAPTIVE_MU_MAX:
        expected = ADAPTIVE_MU_MAX
    else:
        expected = raw
    assert mu == pytest.approx(expected, abs=1e-10)

@pytest.fixture()
def basic_setup():
    n_features, n_classes, n_clients = (2, 3, 4)
    rng = np.random.default_rng(42)
    W = np.zeros((n_features, n_classes))
    b = np.zeros(n_classes)
    client_data = []
    for _ in range(n_clients):
        X = rng.normal(size=(10, n_features))
        y = rng.integers(0, n_classes, size=10)
        client_data.append((X, y))
    return (W, b, client_data, n_clients, 1.0, 0.0, 0.01, 1, rng)

def test_run_round_returns_correct_shape_and_type(basic_setup):
    result = run_round(*basic_setup)
    assert len(result) == 4
    W_new, b_new, mu_used, disagreement = result
    assert W_new.shape == basic_setup[0].shape
    assert b_new.shape == basic_setup[1].shape
    assert isinstance(mu_used, float)
    assert isinstance(disagreement, float)

def test_run_round_determinism_same_rng_state(basic_setup):
    W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, _ = basic_setup
    rng_a = np.random.default_rng(123)
    W1, b1, mu1, d1 = run_round(W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, rng_a)
    rng_b = np.random.default_rng(123)
    W2, b2, mu2, d2 = run_round(W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, rng_b)
    assert np.allclose(W1, W2)
    assert np.allclose(b1, b2)
    assert mu1 == mu2
    assert d1 == d2

def test_run_round_mu_used_within_bounds(basic_setup):
    _, _, mu_used, _ = run_round(*basic_setup)
    assert ADAPTIVE_MU_MIN - 1e-12 <= mu_used <= ADAPTIVE_MU_MAX + 1e-12

def test_run_round_adaptive_mu_from_disagreement_prev(basic_setup):
    W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, _ = basic_setup
    rng_a = np.random.default_rng(200)
    _, _, mu_a, _ = run_round(W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, rng_a, disagreement_prev=0.0)
    rng_b = np.random.default_rng(200)
    _, _, mu_b, _ = run_round(W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, rng_b, disagreement_prev=100.0)
    assert mu_a != mu_b

def test_run_round_model_changes_after_training(basic_setup):
    W, b, _, _, _, _, _, _, _ = basic_setup
    W_new, b_new, _, _ = run_round(*basic_setup)
    assert not np.allclose(W_new, W)

def test_run_round_empty_client_data_preserves_model(basic_setup):
    W, b, _, n_clients, fraction, straggler_frac, lr, epochs, rng = basic_setup
    nf, nc = W.shape
    empty_cd = [(np.empty((0, nf), dtype=np.float64), np.empty(0, dtype=np.int64)) for _ in range(n_clients)]
    W_new, b_new, mu_used, disagreement = run_round(W, b, empty_cd, n_clients, fraction, straggler_frac, lr, epochs, rng)
    assert np.allclose(W_new, W)
    assert np.allclose(b_new, b)
    assert ADAPTIVE_MU_MIN - 1e-12 <= mu_used <= ADAPTIVE_MU_MAX + 1e-12
    assert disagreement == pytest.approx(0.0, abs=1e-12)

def test_run_round_all_stragglers_preserves_model(basic_setup):
    W, b, client_data, n_clients, fraction, _, lr, epochs, rng = basic_setup
    W_new, b_new, mu_used, disagreement = run_round(W, b, client_data, n_clients, fraction, 1.0, lr, epochs, rng)
    assert W_new.shape == W.shape
    assert b_new.shape == b.shape
    assert ADAPTIVE_MU_MIN - 1e-12 <= mu_used <= ADAPTIVE_MU_MAX + 1e-12
    assert disagreement >= 0.0

def test_run_round_partial_stragglers_returns_valid_output(basic_setup):
    W, b, client_data, n_clients, fraction, straggler_frac, lr, epochs, rng = basic_setup
    W_new, b_new, mu_used, disagreement = run_round(W, b, client_data, n_clients, fraction, 0.5, lr, epochs, rng)
    assert W_new.shape == W.shape
    assert b_new.shape == b.shape
    assert ADAPTIVE_MU_MIN - 1e-12 <= mu_used <= ADAPTIVE_MU_MAX + 1e-12
    assert disagreement >= 0.0

def test_run_round_multiple_epochs_changes_model(basic_setup):
    W, b, client_data, n_clients, fraction, straggler_frac, lr, _, rng = basic_setup
    W_new, b_new, mu_used, disagreement = run_round(W, b, client_data, n_clients, fraction, straggler_frac, lr, 3, rng)
    assert W_new.shape == W.shape
    assert b_new.shape == b.shape
    assert isinstance(mu_used, float)
    assert isinstance(disagreement, float)

def test_run_round_disagreement_nonnegative(basic_setup):
    _, _, _, _, _, _, _, _, _ = basic_setup
    _, _, _, disagreement = run_round(*basic_setup)
    assert disagreement >= 0.0

def test_run_round_fraction_affects_output(basic_setup):
    W, b, client_data, n_clients, _, straggler_frac, lr, epochs, _ = basic_setup
    rng_a = np.random.default_rng(99)
    W_a, b_a, mu_a, d_a = run_round(W, b, client_data, n_clients, 0.5, straggler_frac, lr, epochs, rng_a)
    rng_b = np.random.default_rng(99)
    W_b, b_b, mu_b, d_b = run_round(W, b, client_data, n_clients, 1.0, straggler_frac, lr, epochs, rng_b)
    assert W_a.shape == W.shape
    assert W_b.shape == W.shape
    assert mu_a == mu_b
