import numpy as np
import pytest
from data_generator import generate_data
import research_parameters as rp


def test_generate_data_output_shapes():
    """Test that the function returns arrays with the correct shapes."""
    n_samples = 100
    n_channels = 3
    n_anomalies = 5
    seed = 42

    X, y_true, anomaly_indices = generate_data(n_samples, n_channels, n_anomalies, seed)

    assert isinstance(X, np.ndarray)
    assert isinstance(y_true, np.ndarray)
    assert isinstance(anomaly_indices, np.ndarray)

    assert X.shape == (n_samples, n_channels)
    assert y_true.shape == (n_samples,)
    assert anomaly_indices.shape == (n_anomalies,)


def test_generate_data_reproducibility():
    """Test that the same seed produces identical output."""
    n_samples = 50
    n_channels = 2
    n_anomalies = 3
    seed = 123

    X1, y1, a1 = generate_data(n_samples, n_channels, n_anomalies, seed)
    X2, y2, a2 = generate_data(n_samples, n_channels, n_anomalies, seed)

    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)
    assert np.array_equal(a1, a2)


def test_generate_data_different_seeds():
    """Test that different seeds produce different outputs."""
    n_samples = 50
    n_channels = 2
    n_anomalies = 3

    X1, y1, a1 = generate_data(n_samples, n_channels, n_anomalies, 1)
    X2, y2, a2 = generate_data(n_samples, n_channels, n_anomalies, 2)

    assert not np.array_equal(X1, X2)


def test_generate_data_ground_truth_labels():
    """Test that the ground truth labels match the anomaly indices."""
    n_samples = 100
    n_channels = 3
    n_anomalies = 5
    seed = 42

    X, y_true, anomaly_indices = generate_data(n_samples, n_channels, n_anomalies, seed)

    # y_true should be 1 only at anomaly_indices
    expected_y = np.zeros(n_samples, dtype=int)
    expected_y[anomaly_indices] = 1

    assert np.array_equal(y_true, expected_y)

    # Check count of anomalies in y_true
    assert np.sum(y_true) == n_anomalies


def test_generate_data_anomaly_indices_valid():
    """Test that anomaly indices are valid and unique."""
    n_samples = 100
    n_channels = 3
    n_anomalies = 5
    seed = 42

    X, y_true, anomaly_indices = generate_data(n_samples, n_channels, n_anomalies, seed)

    # All indices must be within bounds
    assert np.min(anomaly_indices) >= 0
    assert np.max(anomaly_indices) < n_samples

    # Indices must be unique
    assert len(np.unique(anomaly_indices)) == n_anomalies


def test_generate_data_anomalies_are_deviations():
    """
    Test that anomalies are injected as significant deviations from the baseline.
    A neutral implementation (e.g. returning zeros) would fail this test because
    anomalies would not deviate from the mean of the signal.
    """
    n_samples = 200
    n_channels = 3
    n_anomalies = 10
    seed = 42

    X, y_true, anomaly_indices = generate_data(n_samples, n_channels, n_anomalies, seed)

    # We expect anomalies to be significant deviations.
    # Using the noise sigma from parameters to define a threshold.
    # If the implementation is neutral (zeros), deviation is 0, which is < rp.NOISE_SIGMA.
    # If the implementation injects anomalies with magnitude >= rp.ANOMALY_SIGMA_MIN * rp.NOISE_SIGMA,
    # they should exceed this threshold (assuming ANOMALY_SIGMA_MIN > 0 and reasonable noise).
    
    for idx in anomaly_indices:
        sample = X[idx]
        # We don't know the exact baseline, so we check if the sample is "far" from the global mean
        # or if it has high variance relative to neighbors. 
        # Simpler robust check: The norm of the sample should be larger than a typical noise scale
        # or at least, the sample should not be identical to the average of the clean data.
        
        # Let's calculate the mean of the 'clean' data (approximation using all data, bias is small for small n_anomalies)
        # Better: Check if the anomaly sample is significantly different from the local median/mean.
        
        # Simple positive test: Anomalies are deviations. If the generator returns all zeros,
        # all samples are 0. Deviation from mean (0) is 0.
        # If the generator adds noise + anomaly, the anomaly sample has a spike.
        
        # Let's verify that at least one channel of the anomaly sample differs from the mean of the *same channel*
        # by an amount larger than the noise sigma (since anomalies are multiples of noise sigma).
        
        # Estimate mean per channel from all data (approximate)
        channel_means = np.mean(X, axis=0)
        
        # For the specific anomaly sample, check deviation from channel means
        deviations = np.abs(sample - channel_means)
        
        # If any channel deviates by more than noise sigma, it's a positive signal of anomaly injection.
        # Note: This might fail if the anomaly is negative and small, but spec says magnitude is 
        # uniformly drawn between MIN and MAX sigma. MIN is likely > 0.
        assert np.max(deviations) > rp.NOISE_SIGMA, f"Anomaly at {idx} does not deviate from mean by > noise sigma"


def test_generate_data_types():
    """Test that returned arrays have expected numeric dtypes."""
    n_samples = 10
    n_channels = 2
    n_anomalies = 1
    seed = 0

    X, y_true, anomaly_indices = generate_data(n_samples, n_channels, n_anomalies, seed)

    # X should be floating point
    assert X.dtype.kind == 'f'
    
    # y_true should be integer (label)
    assert y_true.dtype.kind == 'i' or y_true.dtype.kind == 'b'
    
    # anomaly_indices should be integer
    assert anomaly_indices.dtype.kind == 'i' or anomaly_indices.dtype.kind == 'u'
