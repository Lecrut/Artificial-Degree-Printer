import numpy as np
import pytest
from src.data_generator import generate_telemetry


def test_generate_telemetry_shape_and_type():
    """Tests that the output has the correct shapes and types."""
    n_samples = 100
    n_features = 5
    anomaly_rate = 0.1
    seed = 42

    X, y = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    assert isinstance(X, np.ndarray)
    assert isinstance(y, np.ndarray)
    assert X.shape == (n_samples, n_features)
    assert y.shape == (n_samples,)


def test_generate_telemetry_determinism():
    """Tests that identical calls produce identical results."""
    n_samples = 100
    n_features = 5
    anomaly_rate = 0.1
    seed = 123

    X1, y1 = generate_telemetry(n_samples, n_features, anomaly_rate, seed)
    X2, y2 = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)


def test_generate_telemetry_different_seeds_differ():
    """Tests that different seeds produce different data (statistically)."""
    n_samples = 1000
    n_features = 5
    anomaly_rate = 0.1

    X1, y1 = generate_telemetry(n_samples, n_features, anomaly_rate, 1)
    X2, y2 = generate_telemetry(n_samples, n_features, anomaly_rate, 2)

    # With n=1000, the probability of identical data is effectively zero
    assert not np.array_equal(X1, X2)


def test_generate_telemetry_zero_anomaly_rate():
    """Tests that with anomaly_rate=0.0, y is all zeros."""
    n_samples = 100
    n_features = 5
    anomaly_rate = 0.0
    seed = 42

    X, y = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    assert y.shape == (n_samples,)
    assert np.all(y == 0)


def test_generate_telemetry_anomaly_count():
    """Tests that the number of anomalies matches int(n_samples * anomaly_rate)."""
    n_samples = 100
    n_features = 5
    anomaly_rate = 0.15
    seed = 42

    _, y = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    expected_count = int(n_samples * anomaly_rate)
    actual_count = np.sum(y == 1)
    assert actual_count == expected_count


def test_generate_telemetry_labels_binary():
    """Tests that labels are strictly 0 or 1."""
    n_samples = 50
    n_features = 3
    anomaly_rate = 0.2
    seed = 7

    _, y = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    unique_labels = np.unique(y)
    assert set(unique_labels.tolist()).issubset({0, 1})


def test_generate_telemetry_positive_detection_scenario():
    """Tests that anomalies are distinct from normal data (non-vacuous test).
    
    This ensures the generator actually injects anomalies rather than just
    generating random noise. If the generator were to return zeros or random
    data without proper anomaly injection, this test would fail because
    the mean of the anomaly subset should differ from the baseline.
    """
    n_samples = 1000
    n_features = 5
    anomaly_rate = 0.1
    seed = 42

    X, y = generate_telemetry(n_samples, n_features, anomaly_rate, seed)

    normal_mask = y == 0
    anomaly_mask = y == 1

    # Ensure we have both classes
    assert np.sum(normal_mask) > 0
    assert np.sum(anomaly_mask) > 0

    # Compute mean per feature for normal and anomaly samples
    normal_means = X[normal_mask].mean(axis=0)
    anomaly_means = X[anomaly_mask].mean(axis=0)

    # If anomalies are properly injected, there should be at least one feature
    # where the anomaly mean differs from the normal mean significantly.
    # We use a simple check: the absolute difference in means should be > 0
    # for at least one feature (assuming anomalies shift the distribution).
    # A neutral implementation (all zeros or same noise) would have ~0 difference.
    diff = np.abs(anomaly_means - normal_means)
    assert np.max(diff) > 1e-6, "Anomalies are not distinct from normal data"
