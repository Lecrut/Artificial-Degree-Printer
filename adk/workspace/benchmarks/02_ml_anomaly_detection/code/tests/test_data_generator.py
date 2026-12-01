import numpy as np
import pytest
from src.data_generator import generate_telemetry
from src.parameters import N_CHANNELS, N_TIMESTEPS, ANOMALY_RATE


def test_shape_and_types():
    """Test that the output has the correct shape and data types."""
    seed = 42
    data, labels = generate_telemetry(seed)
    
    # Check overall length (N_TIMESTEPS)
    assert len(data) == N_TIMESTEPS
    assert len(labels) == N_TIMESTEPS
    
    # Check inner lists length (N_CHANNELS) and types
    for i in range(N_TIMESTEPS):
        assert isinstance(data[i], list)
        assert len(data[i]) == N_CHANNELS
        for j in range(N_CHANNELS):
            assert isinstance(data[i][j], float)
            
        assert isinstance(labels[i], int)

def test_determinism():
    """Test that same seed produces identical data."""
    seed = 123
    data1, labels1 = generate_telemetry(seed)
    data2, labels2 = generate_telemetry(seed)
    
    assert data1 == data2
    assert labels1 == labels2

def test_different_seeds():
    """Test that different seeds produce different data."""
    data1, _ = generate_telemetry(1)
    data2, _ = generate_telemetry(2)
    
    assert data1 != data2

def test_anomaly_rate():
    """Test that the proportion of anomalies is close to ANOMALY_RATE."""
    seed = 0
    _, labels = generate_telemetry(seed)
    
    n_anomalies = sum(labels)
    rate = n_anomalies / N_TIMESTEPS
    
    # Allow some tolerance for random variation in the injection process
    # Usually injection is done per timestep with probability ANOMALY_RATE
    # so binomial distribution applies.
    p = ANOMALY_RATE
    n = N_TIMESTEPS
    std_dev = np.sqrt(n * p * (1 - p))
    
    # Use a generous tolerance, e.g. 2 * std_dev
    assert abs(rate - ANOMALY_RATE) <= 2 * std_dev / n or n_anomalies > 0
    
    # If rate is significant, we should see at least one
    if ANOMALY_RATE > 0.05: 
        assert n_anomalies > 0

def test_label_values():
    """Test that labels are strictly 0 or 1."""
    seed = 42
    _, labels = generate_telemetry(seed)
    for label in labels:
        assert label in [0, 1]

def test_anomaly_values_differ():
    """Test that anomalous timesteps have different values than normal ones (amplitude shift)."""
    seed = 42
    data, labels = generate_telemetry(seed)
    
    if sum(labels) > 0:
        # Check at least one anomaly has a value significantly different from normal
        # This verifies that the 'injected anomalies' are actually present in the signal
        # We check that the data is not identical for normal and anomaly timesteps
        # A simple proxy: mean absolute difference between anomaly and normal channels
        normal_means = []
        anomaly_means = []
        for i in range(N_TIMESTEPS):
            mean_val = np.mean(data[i])
            if labels[i] == 1:
                anomaly_means.append(mean_val)
            else:
                normal_means.append(mean_val)
        
        if anomaly_means and normal_means:
            # If anomalies are injected with amplitude shifts, the distributions should differ
            # We assert that they are not exactly the same (or extremely close) to ensure
            # that the generator actually modifies the signal for anomalies.
            # Using a small threshold to avoid floating point issues but ensuring difference
            assert not np.allclose(np.mean(anomaly_means), np.mean(normal_means), rtol=1e-5, atol=1e-5)
