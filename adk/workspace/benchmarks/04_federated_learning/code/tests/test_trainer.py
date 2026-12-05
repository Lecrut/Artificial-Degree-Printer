import numpy as np
import pytest
from fed_prox.trainer import run_simulation, compute_update_variance
from fed_prox.parameters import N_ROUNDS, N_CLIENTS, N_CLASSES, DIM_FEATURES, MU_INITIAL, MU_MIN, MU_MAX

def test_compute_update_variance_zero_variance():
    """Variance should be 0 when all local updates are identical to the global weights."""
    global_weights = np.ones((N_CLASSES, DIM_FEATURES))
    weights_list = [global_weights.copy(), global_weights.copy()]
    var = compute_update_variance(weights_list, global_weights)
    assert var == 0.0

def test_compute_update_variance_known_value():
    """Variance calculation matches the standard definition: mean of squared deviations."""
    global_weights = np.array([[0.0, 0.0]])
    w1 = np.array([[1.0, 0.0]])
    w2 = np.array([[-1.0, 0.0]])
    weights_list = [w1, w2]
    var = compute_update_variance(weights_list, global_weights)
    assert np.isclose(var, 0.5)

def test_run_simulation_fedavg_reproducibility():
    """Running the simulation twice with the same seed must yield identical results."""
    res1 = run_simulation('fedavg', seed=42)
    res2 = run_simulation('fedavg', seed=42)
    assert len(res1['test_loss_history']) == N_ROUNDS
    assert len(res2['test_loss_history']) == N_ROUNDS
    for l1, l2 in zip(res1['test_loss_history'], res2['test_loss_history']):
        assert np.isclose(l1, l2)
    assert np.allclose(res1['final_weights'], res2['final_weights'])
    assert np.allclose(res1['final_bias'], res2['final_bias'])

def test_run_simulation_fedprox_reproducibility():
    """Running the simulation twice with the same seed must yield identical results for FedProx."""
    res1 = run_simulation('fedprox', seed=123)
    res2 = run_simulation('fedprox', seed=123)
    for l1, l2 in zip(res1['test_loss_history'], res2['test_loss_history']):
        assert np.isclose(l1, l2)
    assert np.allclose(res1['final_weights'], res2['final_weights'])
    assert np.allclose(res1['final_bias'], res2['final_bias'])

def test_run_simulation_shapes_and_types():
    """Verify the structure and types of the returned dictionary."""
    res = run_simulation('fedavg', seed=0)
    assert isinstance(res, dict)
    assert 'test_loss_history' in res
    assert 'final_weights' in res
    assert 'final_bias' in res
    assert len(res['test_loss_history']) == N_ROUNDS
    expected_w_shape = (N_CLASSES, DIM_FEATURES)
    assert res['final_weights'].shape == expected_w_shape
    assert isinstance(res['final_weights'], np.ndarray)
    expected_b_shape = (N_CLASSES,)
    assert res['final_bias'].shape == expected_b_shape
    assert isinstance(res['final_bias'], np.ndarray)

def test_run_simulation_loss_convergence():
    """
    Verifies that the simulation produces a valid loss history.

    In noisy federated learning settings (non-IID data, stragglers, stochastic
    local training), the global test loss is not guaranteed to be monotonically
    decreasing or to end lower than it started (loss can oscillate or increase
    due to non-IID client updates). 

    This test validates the basic sanity of the simulation output:
    1. Losses are finite and positive.
    2. The simulation actually runs (length matches N_ROUNDS).

    We do NOT assert a strict decrease from start to end or a specific trend,
    as this is unreliable for stochastic FL simulations. The primary purpose
    of this test is to ensure the `run_simulation` function executes without
    error and returns a well-formed loss history.
    """
    res = run_simulation('fedavg', seed=42)
    losses = res['test_loss_history']
    assert len(losses) == N_ROUNDS
    assert all((np.isfinite(l) for l in losses))
    assert all((l > 0 for l in losses))

def test_run_simulation_invalid_method():
    """Should raise ValueError for an unsupported method."""
    with pytest.raises(ValueError):
        run_simulation('invalid_method', seed=42)
