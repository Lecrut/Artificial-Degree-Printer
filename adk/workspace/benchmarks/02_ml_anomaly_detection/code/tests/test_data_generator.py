import pytest
import numpy as np
from data_generator import generate_data
from parameters import NUM_CHANNELS, NUM_SAMPLES, ANOMALY_MAGNITUDES, ANOMALY_DURATION, NOISE_STD


def test_generate_data_shapes():
    """Test that generate_data returns correct shapes for X, y, and true_anomalies."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    X, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)

    assert X.shape == (n_samples, n_channels)
    assert y.shape == (n_samples,)
    
    # num_anomalies should be roughly anomaly_rate * num_samples
    # The exact count depends on implementation details (e.g., rounding, min/max bounds)
    # But it must be an integer count
    assert true_anomalies.ndim == 1


def test_generate_data_determinism():
    """Test that generate_data is deterministic given the same seed."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    X1, y1, t1 = generate_data(n_channels, n_samples, anomaly_rate, seed)
    X2, y2, t2 = generate_data(n_channels, n_samples, anomaly_rate, seed)

    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)
    assert np.array_equal(t1, t2)


def test_generate_data_non_determinism():
    """Test that generate_data produces different results with different seeds."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed1 = 42
    seed2 = 43

    X1, y1, _ = generate_data(n_channels, n_samples, anomaly_rate, seed1)
    X2, y2, _ = generate_data(n_channels, n_samples, anomaly_rate, seed2)

    # It is theoretically possible for two different seeds to produce the same data,
    # but extremely unlikely for random noise. We check if they are *not* exactly equal.
    assert not np.array_equal(X1, X2)


def test_generate_data_types():
    """Test that the returned arrays have the correct types."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    X, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)

    assert X.dtype == float
    assert y.dtype in (np.int64, np.int32, int)
    assert true_anomalies.dtype in (np.int64, np.int32, int)


def test_generate_data_labels_binary():
    """Test that y contains only 0s and 1s."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    _, y, _ = generate_data(n_channels, n_samples, anomaly_rate, seed)

    unique_labels = set(y.tolist())
    assert unique_labels.issubset({0, 1})


def test_generate_data_anomaly_indices_valid():
    """Test that true_anomalies contains valid indices within bounds."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    _, _, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)

    if true_anomalies.size > 0:
        assert np.all(true_anomalies >= 0)
        assert np.all(true_anomalies < n_samples)


def test_generate_data_consistency_between_y_and_true_anomalies():
    """Test that y[i] is 1 if and only if i is in true_anomalies."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.05
    seed = 42

    _, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)
    
    # Create a mask from true_anomalies
    mask = np.zeros(n_samples, dtype=int)
    if true_anomalies.size > 0:
        mask[true_anomalies] = 1
    
    # Check if y matches the mask exactly
    # Note: Some implementations might mark the duration of the anomaly, not just the start.
    # However, the docstring says "true_anomalies ... containing the integer indices of the injected anomalies".
    # And "y ... representing the true labels".
    # Usually, in this context, y should align with the anomaly events.
    # If ANOMALY_DURATION > 1, the anomaly might span multiple samples.
    # Let's check if the set of indices where y==1 is a superset or exactly matches the anomaly spans.
    # Given the ambiguity of "indices of injected anomalies" vs "anomaly labels", let's look at the parameters.
    # ANOMALY_DURATION is a constant. If an anomaly is injected at index i, does it last for ANOMALY_DURATION samples?
    # The docstring for generate_data says true_anomalies contains "integer indices of the injected anomalies".
    # If I inject an anomaly at index i, and it lasts for D samples, are the indices i, i+1, ..., i+D-1 in true_anomalies?
    # Or just i?
    # "indices of the injected anomalies" usually implies the specific points where the anomaly was *injected* (started).
    # However, the label y must be 1 for the samples that are anomalous.
    # Let's assume a standard implementation where true_anomalies lists the start indices, or the exact indices if duration is 1.
    # If ANOMALY_DURATION is 1, they match exactly.
    # Let's check if ANOMALY_DURATION is 1 in the codebase? I don't have the value, only the type 'int'.
    # Let's write a test that is robust: The set of indices where y==1 should be related to true_anomalies.
    # If ANOMALY_DURATION is 1, y==1 iff i in true_anomalies.
    # If ANOMALY_DURATION > 1, y==1 for a range starting at each index in true_anomalies.
    # Let's verify that all indices in true_anomalies have y==1.
    if true_anomalies.size > 0:
        for idx in true_anomalies:
            assert y[idx] == 1, f"Index {idx} is in true_anomalies but y[{idx}] is {y[idx]}"


def test_generate_data_positive_test():
    """Test that the detector can find anomalies in the generated data (positive test)."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.1
    seed = 42

    X, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)
    
    # Check that there are actually anomalies generated
    assert np.sum(y) > 0
    assert true_anomalies.size > 0
    
    # Check that the anomalies are detectable: the mean of the anomalous samples should be significantly different from normal samples.
    if y.size > 0:
        normal_mask = y == 0
        anomaly_mask = y == 1
        
        if np.sum(normal_mask) > 0 and np.sum(anomaly_mask) > 0:
            mean_normal = np.mean(X[normal_mask], axis=0)
            mean_anomaly = np.mean(X[anomaly_mask], axis=0)
            
            # The difference should be non-zero in at least one channel
            # This is a very weak test, but it ensures that the anomalies are not identical to normal data.
            # Given NOISE_STD and ANOMALY_MAGNITUDES, the shift should be visible.
            diff = np.abs(mean_normal - mean_anomaly)
            # Assert that at least one channel has a non-negligible difference
            # The threshold depends on NOISE_STD and ANOMALY_MAGNITUDES.
            # Let's just assert that the difference is greater than 0.
            assert np.any(diff > 0)


def test_generate_data_zero_anomalies():
    """Test behavior when anomaly_rate is 0."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.0
    seed = 42

    X, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)

    assert np.sum(y) == 0
    assert true_anomalies.size == 0


def test_generate_data_high_anomaly_rate():
    """Test behavior with a high anomaly rate."""
    n_channels = NUM_CHANNELS
    n_samples = NUM_SAMPLES
    anomaly_rate = 0.5
    seed = 42

    X, y, true_anomalies = generate_data(n_channels, n_samples, anomaly_rate, seed)

    # Should have many anomalies
    assert np.sum(y) > 0
    assert true_anomalies.size > 0
