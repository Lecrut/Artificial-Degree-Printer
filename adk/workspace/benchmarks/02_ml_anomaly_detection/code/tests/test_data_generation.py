import numpy as np
import parameters
from data_generation import generate_dataset


def test_generate_dataset_shape():
    """Test that generate_dataset returns arrays with correct shapes."""
    n_samples = 10
    n_channels = 3
    seq_length = parameters.SEQ_LENGTH
    data, labels = generate_dataset(n_samples, n_channels)
    assert data.shape == (n_samples, n_channels * seq_length)
    assert labels.shape == (n_samples,)


def test_generate_dataset_labels_binary():
    """Test that generated labels are binary."""
    n_samples = 100
    n_channels = 2
    _, labels = generate_dataset(n_samples, n_channels)
    
    # Labels should only contain 0 or 1
    unique_labels = np.unique(labels)
    assert np.array_equal(unique_labels, [0., 1.]) or np.all(np.isin(unique_labels, [0, 1]))


def test_generate_dataset_determinism():
    """Test that generate_dataset is deterministic with the same seed."""
    n_samples = 20
    n_channels = 3
    data1, labels1 = generate_dataset(n_samples, n_channels)
    data2, labels2 = generate_dataset(n_samples, n_channels)
    
    assert np.array_equal(data1, data2), "Data should be identical for same inputs due to deterministic seeds."
    assert np.array_equal(labels1, labels2), "Labels should be identical for same inputs."


def test_generate_dataset_contains_noise():
    """Test that generated data is not purely constant/zero (has noise)."""
    n_samples = 50
    n_channels = 2
    data, _ = generate_dataset(n_samples, n_channels)
    
    # Check variance to ensure noise is present
    assert np.var(data) > 1e-6, "Generated data should have non-zero variance due to noise."


def test_generate_dataset_injects_anomalies():
    """Test that anomalies are actually injected into the data.
    
    Since ANOMALY_RATE is defined in parameters and typically > 0,
    we expect some samples to have labels == 1.
    """
    n_samples = 100
    n_channels = 3
    _, labels = generate_dataset(n_samples, n_channels)
    
    # With a reasonable number of samples and anomaly rate, we should see at least one anomaly
    assert np.any(labels == 1), f"Expected anomalies in labels, but got none. Rate: {parameters.ANOMALY_RATE}"


def test_generate_dataset_negative_samples():
    """Test that generate_dataset raises ValueError for negative samples."""
    import pytest
    
    with pytest.raises(ValueError):
        generate_dataset(-10, 3)


def test_generate_dataset_zero_channels():
    """Test that generate_dataset handles zero channels gracefully or raises error.
    
    Depending on implementation, this might raise ValueError or return empty arrays.
    Here we assume it might raise an error or return shape (0, 0) if n_samples > 0 is invalid.
    However, based on standard library behaviors, passing 0 channels might result in shape issues.
    Let's test that it doesn't crash unexpectedly for valid small inputs first.
    """
    try:
        data, labels = generate_dataset(10, 0)
        # If it succeeds, check shapes
        assert data.shape == (10, 0) or data.size == 0
        assert labels.shape == (10,)
    except ValueError:
        # Acceptable if implementation rejects 0 channels
        pass


def test_generate_dataset_signal_properties():
    """Test that clean parts of the signal have expected properties based on parameters."""
    n_samples = 50
    n_channels = 2
    data, labels = generate_dataset(n_samples, n_channels)
    
    # Check that the data is finite
    assert np.all(np.isfinite(data)), "Data contains non-finite values (NaN/Inf)"
    
    # Check that standard deviation is close to expected noise level for clean samples
    # Filter out anomalous samples
    clean_data = data[labels == 0]
    if len(clean_data) > 0:
        std_dev = np.std(clean_data)
        # Allow some tolerance because of small sample size and specific anomaly injection patterns affecting global stats
        # But it should be roughly proportional to NOISE_STD
        assert 0.5 * parameters.NOISE_STD < std_dev < 2.0 * parameters.NOISE_STD, \
            f"Standard deviation {std_dev} is not consistent with noise level {parameters.NOISE_STD}"