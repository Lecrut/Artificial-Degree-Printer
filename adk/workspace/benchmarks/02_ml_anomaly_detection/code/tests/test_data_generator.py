import numpy as np
import pytest
from src.data_generator import generate_synthetic_data
from academic_blueprint.parameters import (
    N_CHANNELS,
    N_TIMESTEPS,
    N_SAMPLES,
    ANOMALY_RATIO,
)


def test_output_structure():
    """Test that the function returns a tuple of two lists with correct lengths."""
    data, labels = generate_synthetic_data(seed=42)
    
    assert isinstance(data, list)
    assert isinstance(labels, list)
    assert len(data) == N_SAMPLES
    assert len(labels) == N_SAMPLES


def test_array_shapes():
    """Test that each element in the returned lists has the correct shape."""
    data, labels = generate_synthetic_data(seed=42)
    
    for i in range(N_SAMPLES):
        assert data[i].shape == (N_TIMESTEPS, N_CHANNELS), f"Data array {i} has wrong shape"
        assert labels[i].shape == (N_TIMESTEPS,), f"Label array {i} has wrong shape"


def test_determinism():
    """Test that calling with the same seed returns identical results."""
    data1, labels1 = generate_synthetic_data(seed=123)
    data2, labels2 = generate_synthetic_data(seed=123)
    
    for i in range(N_SAMPLES):
        assert np.array_equal(data1[i], data2[i]), f"Data array {i} is not deterministic"
        assert np.array_equal(labels1[i], labels2[i]), f"Label array {i} is not deterministic"


def test_labels_binary():
    """Test that labels contain only 0s and 1s."""
    _, labels = generate_synthetic_data(seed=999)
    
    for i in range(N_SAMPLES):
        unique_vals = np.unique(labels[i])
        assert set(unique_vals).issubset({0, 1}), f"Label array {i} contains non-binary values"


def test_anomaly_ratio_approximation():
    """Test that the proportion of anomalous timesteps is close to ANOMALY_RATIO."""
    _, labels = generate_synthetic_data(seed=42)
    
    total_timesteps = 0
    total_anomalies = 0
    for i in range(N_SAMPLES):
        total_timesteps += N_TIMESTEPS
        total_anomalies += int(np.sum(labels[i] == 1))
        
    observed_ratio = total_anomalies / total_timesteps
    # Allow a tolerance since the ratio might be rounded to whole timesteps
    assert abs(observed_ratio - ANOMALY_RATIO) < 0.05, (
        f"Observed anomaly ratio {observed_ratio} is not close to expected {ANOMALY_RATIO}"
    )


def test_anomalies_detected():
    """Positive test: ensure that anomalies are actually present (not all zeros)."""
    _, labels = generate_synthetic_data(seed=42)
    
    any_anomalies = False
    for i in range(N_SAMPLES):
        if np.any(labels[i] == 1):
            any_anomalies = True
            break
    
    assert any_anomalies, "No anomalies were detected in the generated labels"


def test_different_seeds_produce_different_data():
    """Test that different seeds produce different datasets."""
    data1, _ = generate_synthetic_data(seed=1)
    data2, _ = generate_synthetic_data(seed=2)
    
    are_equal = True
    for i in range(N_SAMPLES):
        if not np.array_equal(data1[i], data2[i]):
            are_equal = False
            break
    
    assert not are_equal, "Different seeds produced identical datasets"
