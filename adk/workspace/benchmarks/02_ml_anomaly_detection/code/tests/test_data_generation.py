import numpy as np
import pytest
from data_generation import generate_data
from research_parameters import N_CHANNELS, N_SAMPLES, ANOMALY_FRACTION


def test_return_types_and_shapes():
    """Test that generate_data returns a tuple of (numpy array, boolean numpy array) with correct shapes."""
    result = generate_data(seed=42, anomaly_magnitude=3.0)
    assert isinstance(result, tuple)
    assert len(result) == 2
    
    data, ground_truth = result
    
    # Check types
    assert isinstance(data, np.ndarray)
    assert isinstance(ground_truth, np.ndarray)
    
    # Check shapes
    assert data.shape == (N_SAMPLES, N_CHANNELS)
    assert ground_truth.shape == (N_SAMPLES,)
    
    # Check dtypes
    assert data.dtype == np.float64 or data.dtype == np.float32
    assert ground_truth.dtype == bool


def test_reproducibility():
    """Test that using the same seed produces identical data."""
    seed = 123
    magnitude = 2.0
    
    data1, gt1 = generate_data(seed=seed, anomaly_magnitude=magnitude)
    data2, gt2 = generate_data(seed=seed, anomaly_magnitude=magnitude)
    
    assert np.array_equal(data1, data2)
    assert np.array_equal(gt1, gt2)


def test_different_seeds_different_data():
    """Test that using different seeds produces different data."""
    magnitude = 2.0
    
    data1, gt1 = generate_data(seed=1, anomaly_magnitude=magnitude)
    data2, gt2 = generate_data(seed=2, anomaly_magnitude=magnitude)
    
    # It is theoretically possible (though extremely unlikely) for two different
    # seeds to produce identical arrays, but for a high-dimensional random process
    # this is negligible. However, to be safe, we check if they are NOT exactly equal.
    assert not np.array_equal(data1, data2)


def test_anomaly_fraction():
    """Test that the number of anomalies matches the expected fraction."""
    seed = 42
    magnitude = 3.0
    _, ground_truth = generate_data(seed=seed, anomaly_magnitude=magnitude)
    
    n_anomalies = np.sum(ground_truth)
    expected_anomalies = int(N_SAMPLES * ANOMALY_FRACTION)
    
    # Depending on implementation, it might be exactly N_SAMPLES * ANOMALY_FRACTION
    # or rounded. We check if it's close.
    # Usually it's `int(N_SAMPLES * ANOMALY_FRACTION)`.
    # Let's allow a small tolerance or check exact match if the implementation is deterministic in count.
    # The docstring says "positions determined by ANOMALY_FRACTION". 
    # Often this means `np.random.choice(N_SAMPLES, size=int(N_SAMPLES*ANOMALY_FRACTION))`.
    # So exact match is expected.
    assert n_anomalies == expected_anomalies


def test_anomaly_magnitude_effect():
    """
    Test that increasing anomaly magnitude increases the deviation of anomalous points 
    from the baseline. 
    
    We calculate the mean Euclidean distance of anomalous points to the centroid of normal points. 
    This distance should be significantly larger for a higher magnitude.
    """
    seed = 42
    mag_low = 1.0
    mag_high = 5.0
    
    data_low, gt_low = generate_data(seed=seed, anomaly_magnitude=mag_low)
    data_high, gt_high = generate_data(seed=seed, anomaly_magnitude=mag_high)
    
    # The random seed ensures the *locations* of anomalies are the same, and the baseline noise is the same. 
    # The anomalies themselves are injected with different magnitudes.
    
    # Calculate mean distance of anomalous points to the mean of normal points.
    def mean_anomaly_distance(data, gt):
        normal_mask = ~gt
        anomaly_mask = gt
        
        if not np.any(anomaly_mask):
            return 0.0
            
        normal_mean = np.mean(data[normal_mask], axis=0)
        anomalies = data[anomaly_mask]
        
        # Euclidean distance from each anomaly to the normal centroid
        distances = np.sqrt(np.sum((anomalies - normal_mean) ** 2, axis=1))
        return np.mean(distances)
    
    dist_low = mean_anomaly_distance(data_low, gt_low)
    dist_high = mean_anomaly_distance(data_high, gt_high)
    
    # Distances for high magnitude should be significantly larger than for low magnitude.
    # Since the baseline is the same, the difference is driven by the injection.
    assert dist_high > dist_low


def test_finite_values():
    """Test that the generated data contains no NaN or Inf values."""
    data, _ = generate_data(seed=1, anomaly_magnitude=3.0)
    assert np.all(np.isfinite(data))
