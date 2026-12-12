import numpy as np
import pytest
from fedprox import run_fedprox
from academic_blueprint import N_CLIENTS, N_FEATURES, ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, BATCH_SIZE, MU_FIXED, MU_ADAPTIVE_INITIAL, MU_ADAPTIVE_MIN, MU_ADAPTIVE_MAX, MU_ADAPTIVE_STEP, GRADIENT_NORM_THRESHOLD

def make_client_data(n_clients=N_CLIENTS, n_features=N_FEATURES, n_classes=3, n_samples=30, seed=42):
    """Create synthetic non-IID client data for testing."""
    rng = np.random.RandomState(seed)
    client_data = []
    for _ in range(n_clients):
        X = rng.randn(n_samples, n_features).astype(np.float64)
        y = rng.randint(0, n_classes, size=n_samples).astype(np.int64)
        client_data.append({'X': X, 'y': y})
    return client_data

def validate_result_structure(result):
    """Validate that result dict has correct structure and types."""
    assert isinstance(result, dict)
    expected_keys = {'rounds', 'final_loss', 'mean_gradient_norm', 'weight_variances', 'mu_trajectory'}
    assert set(result.keys()) == expected_keys
    assert isinstance(result['rounds'], list)
    assert len(result['rounds']) == ROUNDS
    for loss in result['rounds']:
        assert isinstance(loss, (int, float))
        assert loss >= 0
    assert isinstance(result['final_loss'], (int, float))
    assert result['final_loss'] >= 0
    assert isinstance(result['mean_gradient_norm'], (int, float))
    assert result['mean_gradient_norm'] >= 0
    assert isinstance(result['weight_variances'], list)
    for var in result['weight_variances']:
        assert isinstance(var, (int, float))
        assert var >= 0
    assert isinstance(result['mu_trajectory'], list)
    assert len(result['mu_trajectory']) == ROUNDS
    for mu in result['mu_trajectory']:
        assert isinstance(mu, (int, float))
        assert mu >= 0

def test_run_fedprox_fixed_mu_stays_constant():
    """Test that when adaptive=False, mu equals MU_FIXED in all rounds."""
    client_data = make_client_data()
    result = run_fedprox(client_data, straggler_prob=0.0, seed=123, adaptive=False)
    validate_result_structure(result)
    for mu_val in result['mu_trajectory']:
        assert np.isclose(mu_val, MU_FIXED), f'Expected mu={MU_FIXED}, got {mu_val}'

def test_run_fedprox_adaptive_mu_respects_bounds():
    """Test that adaptive mu stays within [MU_ADAPTIVE_MIN, MU_ADAPTIVE_MAX]."""
    client_data = make_client_data()
    result = run_fedprox(client_data, straggler_prob=0.0, seed=456, adaptive=True)
    validate_result_structure(result)
    assert np.isclose(result['mu_trajectory'][0], MU_ADAPTIVE_INITIAL), f"Initial mu should be {MU_ADAPTIVE_INITIAL}, got {result['mu_trajectory'][0]}"
    for mu_val in result['mu_trajectory']:
        assert mu_val >= MU_ADAPTIVE_MIN - 1e-10, f'mu {mu_val} below minimum {MU_ADAPTIVE_MIN}'
        assert mu_val <= MU_ADAPTIVE_MAX + 1e-10, f'mu {mu_val} above maximum {MU_ADAPTIVE_MAX}'

def test_run_fedprox_deterministic_same_seed():
    """Test that two calls with identical arguments produce identical results."""
    client_data = make_client_data()
    straggler_prob = 0.3
    seed = 789
    result1 = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=True)
    result2 = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=True)
    validate_result_structure(result1)
    validate_result_structure(result2)
    assert np.allclose(result1['rounds'], result2['rounds'], rtol=1e-10, atol=1e-12), 'rounds should be identical for same seed'
    assert np.isclose(result1['final_loss'], result2['final_loss'], rtol=1e-10, atol=1e-12), 'final_loss should be identical for same seed'
    assert np.isclose(result1['mean_gradient_norm'], result2['mean_gradient_norm'], rtol=1e-10, atol=1e-12), 'mean_gradient_norm should be identical for same seed'
    assert np.allclose(result1['weight_variances'], result2['weight_variances'], rtol=1e-10, atol=1e-12), 'weight_variances should be identical for same seed'
    assert np.allclose(result1['mu_trajectory'], result2['mu_trajectory'], rtol=1e-10, atol=1e-12), 'mu_trajectory should be identical for same seed'

def test_run_fedprox_different_seeds_produce_different_results():
    """Test that different seeds produce different participant selections/results."""
    client_data = make_client_data()
    straggler_prob = 0.5
    result1 = run_fedprox(client_data, straggler_prob=straggler_prob, seed=100, adaptive=False)
    result2 = run_fedprox(client_data, straggler_prob=straggler_prob, seed=200, adaptive=False)
    validate_result_structure(result1)
    validate_result_structure(result2)
    losses_differ = not np.allclose(result1['rounds'], result2['rounds'], rtol=1e-06, atol=1e-08)
    mu_trajectories_differ = not np.allclose(result1['mu_trajectory'], result2['mu_trajectory'], rtol=1e-06, atol=1e-08)
    assert losses_differ or mu_trajectories_differ, 'Different seeds should produce at least some different results'

def test_run_fedprox_all_stragglers_returns_inf_loss():
    """Test that when all clients are stragglers, final_loss is inf and lists are zeros."""
    client_data = make_client_data()
    straggler_prob = 1.0
    seed = 999
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=False)
    assert isinstance(result, dict)
    assert np.isinf(result['final_loss']), f"Expected inf final_loss, got {result['final_loss']}"
    assert isinstance(result['rounds'], list)
    assert all((loss == 0 for loss in result['rounds'])), f"Expected all zeros in rounds when all stragglers: {result['rounds']}"
    assert isinstance(result['weight_variances'], list)
    assert all((var == 0 for var in result['weight_variances'])), f"Expected all zeros in weight_variances: {result['weight_variances']}"
    assert np.isclose(result['mean_gradient_norm'], 0.0), f"Expected mean_gradient_norm=0.0, got {result['mean_gradient_norm']}"

def test_run_fedprox_empty_client_data_returns_inf_loss():
    """Test that empty client_data returns final_loss=inf with appropriate metrics."""
    client_data = []
    straggler_prob = 0.0
    seed = 111
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=False)
    assert isinstance(result, dict)
    assert np.isinf(result['final_loss']), f"Expected inf final_loss for empty data, got {result['final_loss']}"
    assert isinstance(result['rounds'], list)
    assert len(result['rounds']) == ROUNDS
    assert all((np.isinf(loss) for loss in result['rounds'])), f"Expected all inf in rounds for empty data: {result['rounds']}"
    assert isinstance(result['weight_variances'], list)
    assert all((var == 0 for var in result['weight_variances'])), f'Expected all zeros in weight_variances for empty data'
    assert np.isclose(result['mean_gradient_norm'], 0.0), f'Expected mean_gradient_norm=0.0 for empty data'

def test_run_fedprox_zero_sample_clients_returns_inf_loss():
    """Test that all clients with zero samples returns final_loss=inf."""
    client_data = []
    for _ in range(N_CLIENTS):
        X = np.empty((0, N_FEATURES), dtype=np.float64)
        y = np.empty((0,), dtype=np.int64)
        client_data.append({'X': X, 'y': y})
    straggler_prob = 0.0
    seed = 222
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=False)
    assert isinstance(result, dict)
    assert np.isinf(result['final_loss']), f"Expected inf final_loss for zero samples, got {result['final_loss']}"

def test_run_fedprox_adaptive_mu_changes_with_training():
    """Test that adaptive mu actually changes during training (not constant).
    
    This ensures the adaptive logic is being exercised, not just returning
    the initial value unchanged.
    """
    client_data = make_client_data(n_samples=50, n_classes=3, seed=333)
    straggler_prob = 0.0
    seed = 444
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=True)
    validate_result_structure(result)
    mu_vals = result['mu_trajectory']
    all_same = all((np.isclose(mu_vals[0], mu, rtol=1e-10, atol=1e-12) for mu in mu_vals))
    assert not all_same, f'Adaptive mu should change during training but all values are {mu_vals[0]}'

def test_run_fedprox_loss_decreases_with_training():
    """Test that cross-entropy loss generally decreases over rounds.
    
    While individual rounds might increase, the overall trend should be
    decreasing from first to last round.
    """
    client_data = make_client_data(n_samples=40, n_classes=3, seed=555)
    straggler_prob = 0.0
    seed = 666
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=False)
    validate_result_structure(result)
    initial_loss = result['rounds'][0]
    final_loss = result['final_loss']
    assert final_loss < initial_loss, f"Loss should decrease from {initial_loss} to {final_loss} but didn't"

def test_run_fedprox_partial_straggler_prob_works():
    """Test that run_fedprox works with intermediate straggler probability."""
    client_data = make_client_data()
    straggler_prob = 0.3
    seed = 777
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=True)
    validate_result_structure(result)
    assert not np.isinf(result['final_loss']), 'Should not be inf when some clients participate'
    assert result['final_loss'] >= 0, 'final_loss should be non-negative'

def test_run_fedprox_weight_variances_are_non_negative():
    """Test that weight_variances are all non-negative (variance property)."""
    client_data = make_client_data()
    straggler_prob = 0.2
    seed = 888
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=False)
    validate_result_structure(result)
    for i, var in enumerate(result['weight_variances']):
        assert var >= 0, f'weight_variances[{i}] = {var} is negative'

def test_run_fedprox_mean_gradient_norm_is_finite():
    """Test that mean_gradient_norm is finite and non-negative."""
    client_data = make_client_data()
    straggler_prob = 0.0
    seed = 999
    result = run_fedprox(client_data, straggler_prob=straggler_prob, seed=seed, adaptive=True)
    validate_result_structure(result)
    assert not np.isnan(result['mean_gradient_norm']), 'mean_gradient_norm should not be NaN'
    assert not np.isinf(result['mean_gradient_norm']), 'mean_gradient_norm should not be inf'
    assert result['mean_gradient_norm'] >= 0, f"mean_gradient_norm should be non-negative, got {result['mean_gradient_norm']}"
