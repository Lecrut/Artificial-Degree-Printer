import pytest
import numpy as np
from fed_prox.server import select_clients, aggregate_prox, aggregate_avg

def test_select_clients_deterministic():
    """Test that selection is deterministic for a given seed."""
    n_clients = 10
    threshold = 0.8
    seed = 42
    
    indices1 = select_clients(n_clients, threshold, seed)
    indices2 = select_clients(n_clients, threshold, seed)
    
    assert indices1 == indices2

def test_select_clients_unique_and_range():
    """Test that selected clients are unique integers within valid range."""
    n_clients = 20
    threshold = 0.5
    seed = 123
    
    indices = select_clients(n_clients, threshold, seed)
    
    # Check unique
    assert len(indices) == len(set(indices))
    # Check range
    for idx in indices:
        assert 0 <= idx < n_clients

def test_select_clients_min_one():
    """Test that at least one client is selected."""
    n_clients = 5
    threshold = 0.9
    seed = 42
    
    indices = select_clients(n_clients, threshold, seed)
    
    assert len(indices) >= 1

def test_aggregate_avg_math():
    """Test that FedAvg aggregation computes the correct weighted average."""
    # Global initial params
    weights = np.array([1.0, 2.0])
    bias = np.array([0.5])
    
    # Client updates (local - global)
    # Client 1: local weights [2.0, 2.0] -> update [1.0, 0.0], local bias [1.5] -> update [1.0]
    # Client 2: local weights [3.0, 4.0] -> update [2.0, 2.0], local bias [0.5] -> update [0.0]
    weights_list = [np.array([1.0, 0.0]), np.array([2.0, 2.0])]
    bias_list = [np.array([1.0]), np.array([0.0])]
    
    n_participants = 2
    
    new_weights, new_bias = aggregate_avg(weights_list, weights, bias_list, bias, n_participants)
    
    # Expected: global + mean(updates)
    # Mean weight update: [(1.0+2.0)/2, (0.0+2.0)/2] = [1.5, 1.0]
    # New weights: [1.0, 2.0] + [1.5, 1.0] = [2.5, 3.0]
    # Mean bias update: [(1.0+0.0)/2] = [0.5]
    # New bias: [0.5] + [0.5] = [1.0]
    
    assert np.allclose(new_weights, np.array([2.5, 3.0]))
    assert np.allclose(new_bias, np.array([1.0]))

def test_aggregate_prox_mu_zero():
    """Test that FedProx with mu=0 is equivalent to FedAvg."""
    weights = np.array([0.0, 0.0])
    bias = np.array([0.0])
    
    weights_list = [np.array([1.0, 2.0]), np.array([3.0, 4.0])]
    bias_list = [np.array([0.1]), np.array([0.2])]
    
    n_participants = 2
    mu = 0.0
    
    prox_weights, prox_bias = aggregate_prox(weights_list, weights, bias_list, bias, mu, n_participants)
    avg_weights, avg_bias = aggregate_avg(weights_list, weights, bias_list, bias, n_participants)
    
    assert np.allclose(prox_weights, avg_weights)
    assert np.allclose(prox_bias, avg_bias)

def test_aggregate_prox_shapes():
    """Test that the output shapes match the input shapes."""
    weights = np.array([1.0, 2.0, 3.0])
    bias = np.array([0.0, 0.0])
    
    weights_list = [np.ones((3,)), np.ones((3,))]
    bias_list = [np.ones((2,)), np.ones((2,))]
    
    n_participants = 2
    mu = 0.1
    
    new_weights, new_bias = aggregate_prox(weights_list, weights, bias_list, bias, mu, n_participants)
    
    assert new_weights.shape == (3,)
    assert new_bias.shape == (2,)
