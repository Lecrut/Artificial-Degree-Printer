import numpy as np
import pytest
from data_generator import generate_dataset
from parameters import N_CHANNELS, N_SAMPLES


def test_generate_dataset_structure():
    """Test that the returned dictionary contains the required keys with correct types."""
    seed = 42
    result = generate_dataset(seed)
    
    assert isinstance(result, dict)
    assert 'data' in result
    assert 'anomaly_positions' in result
    
    assert isinstance(result['data'], np.ndarray)
    assert isinstance(result['anomaly_positions'], np.ndarray)


def test_generate_dataset_shape():
    """Test that the data array has the correct shape (N_SAMPLES, N_CHANNELS)."""
    seed = 42
    result = generate_dataset(seed)
    
    data = result['data']
    expected_shape = (N_SAMPLES, N_CHANNELS)
    
    assert data.shape == expected_shape
    
    # anomaly_positions should be 1D
    assert result['anomaly_positions'].ndim == 1


def test_generate_dataset_determinism():
    """Test that two calls with the same seed return identical results."""
    seed = 42
    result1 = generate_dataset(seed)
    result2 = generate_dataset(seed)
    
    assert np.array_equal(result1['data'], result2['data'])
    assert np.array_equal(result1['anomaly_positions'], result2['anomaly_positions'])


def test_generate_dataset_different_seeds():
    """Test that different seeds produce different results."""
    result1 = generate_dataset(1)
    result2 = generate_dataset(2)
    
    # Data should be different (with very high probability)
    assert not np.array_equal(result1['data'], result2['data'])


def test_generate_dataset_anomaly_positions_valid():
    """Test that anomaly positions are valid indices within the data range."""
    seed = 42
    result = generate_dataset(seed)
    
    positions = result['anomaly_positions']
    
    # All positions should be non-negative and less than N_SAMPLES
    assert np.all(positions >= 0)
    assert np.all(positions < N_SAMPLES)
    
    # Positions should be integers
    assert positions.dtype == np.int64 or positions.dtype == np.int32


def test_generate_dataset_anomalies_injected():
    """Test that anomalies are actually present in the data at the marked positions."""
    seed = 42
    result = generate_dataset(seed)
    
    data = result['data']
    positions = result['anomaly_positions']
    
    # If there are anomaly positions, check that values at those positions are significantly different
    if len(positions) > 0:
        # Calculate mean and std of normal data (excluding anomaly positions)
        normal_mask = np.ones(N_SAMPLES, dtype=bool)
        for pos in positions:
            normal_mask[pos] = False
        
        normal_data = data[normal_mask, :]
        data_mean = np.mean(normal_data, axis=0)
        data_std = np.std(normal_data, axis=0)
        
        # At anomaly positions, at least one channel should deviate significantly
        anomaly_detected = False
        for pos in positions:
            anomaly_row = data[pos, :]
            # Check if any channel deviates by more than 2 standard deviations from mean
            deviations = np.abs(anomaly_row - data_mean) / data_std
            if np.any(deviations > 2.0):
                anomaly_detected = True
                break
        
        assert anomaly_detected, "No significant anomaly detected at marked positions"


def test_generate_dataset_data_types():
    """Test that the data array contains numeric values."""
    seed = 42
    result = generate_dataset(seed)
    
    data = result['data']
    
    # Data should be a numeric type
    assert np.issubdtype(data.dtype, np.number)


def test_generate_dataset_no_negative_positions():
    """Test that there are no negative anomaly positions."""
    seed = 42
    result = generate_dataset(seed)
    
    positions = result['anomaly_positions']
    
    if len(positions) > 0:
        assert np.min(positions) >= 0
