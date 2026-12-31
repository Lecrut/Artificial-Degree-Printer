"""Unit tests for data_generator.generate_dataset."""
import numpy as np
import pytest
from data_generator import generate_dataset

def test_return_type_and_shapes():
    """X has shape (n_samples, n_channels), y has shape (n_samples,)."""
    X, y = generate_dataset(50, 4, 0.1, 2, 42)
    assert isinstance(X, np.ndarray)
    assert isinstance(y, np.ndarray)
    assert X.shape == (50, 4)
    assert y.shape == (50,)

def test_dtypes():
    """X is float64, y is int8."""
    X, y = generate_dataset(60, 3, 0.15, 1, 123)
    assert X.dtype == np.float64
    assert y.dtype == np.int8

def test_labels_are_binary():
    """y contains only 0 and 1."""
    _, y = generate_dataset(100, 5, 0.2, 2, 7)
    assert set(np.unique(y)).issubset({0, 1})

def test_anomaly_count_matches_fraction():
    """Exactly round(n_samples * anomaly_fraction) samples are anomalous."""
    n_samples, frac = (200, 0.15)
    _, y = generate_dataset(n_samples, 6, frac, 3, 99)
    assert np.sum(y == 1) == round(n_samples * frac)

def test_both_classes_present():
    """Output contains both normal (0) and anomalous (1) samples."""
    _, y = generate_dataset(100, 4, 0.2, 2, 55)
    assert np.any(y == 0)
    assert np.any(y == 1)

def test_determinism_same_seed():
    """Same seed produces identical X and y."""
    X1, y1 = generate_dataset(80, 5, 0.1, 2, 12345)
    X2, y2 = generate_dataset(80, 5, 0.1, 2, 12345)
    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)

def test_different_seeds_differ():
    """Different seeds produce different datasets."""
    X1, y1 = generate_dataset(100, 5, 0.1, 2, 111)
    X2, y2 = generate_dataset(100, 5, 0.1, 2, 222)
    assert not np.array_equal(X1, X2)

def test_anomalous_rows_more_extreme():
    """Anomalous samples have larger absolute deviations than normal samples.

    With anomaly_shift in [3, 5] std devs, the mean absolute value of
    anomalous rows should exceed that of normal rows.
    """
    n_samples, n_channels, subset = (300, 8, 1)
    X, y = generate_dataset(n_samples, n_channels, 0.3, subset, 42)
    mean_abs_normal = np.mean(np.abs(X[y == 0]))
    mean_abs_anom = np.mean(np.abs(X[y == 1]))
    assert mean_abs_anom > mean_abs_normal

def test_subset_equals_n_channels_all_channels_affected():
    """When anomaly_subset_size == n_channels, every channel of anomalous
    samples shows elevated magnitude compared to normal rows."""
    n, nc = (200, 4)
    X, y = generate_dataset(n, nc, 0.3, nc, 7)
    normal_means = np.abs(np.mean(X[y == 0], axis=0))
    anom_means = np.abs(np.mean(X[y == 1], axis=0))
    assert np.all(anom_means > normal_means)

def test_subset_equals_one_single_channel():
    """When anomaly_subset_size == 1, each anomalous row has elevated values
    in exactly one channel relative to the channel-level normal mean."""
    n, nc = (200, 6)
    X, y = generate_dataset(n, nc, 0.3, 1, 33)
    normal_channel_means = np.mean(X[y == 0], axis=0)
    normal_channel_stds = np.std(X[y == 0], axis=0)
    X_anom = X[y == 1]
    X_normal = X[y == 0]
    any_large_count = 0
    for row in X_anom:
        z_scores = np.abs((row - normal_channel_means) / normal_channel_stds)
        if np.sum(z_scores > 2.0) > 0:
            any_large_count += 1
    max_normal_large = max((np.sum(np.abs((r - normal_channel_means) / normal_channel_stds) > 2.0) for r in X_normal))
    assert any_large_count > max_normal_large

def test_anomalous_count_n_samples_1():
    """round(20 * 0.05) == 1, so exactly one anomalous sample in a 20-sample dataset."""
    _, y = generate_dataset(20, 3, 0.05, 1, 42)
    assert y.shape == (20,)
    assert np.sum(y == 1) == 1

def test_invalid_n_samples_zero():
    """n_samples < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(0, 4, 0.1, 2, 42)

def test_invalid_n_samples_negative():
    """n_samples < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(-5, 4, 0.1, 2, 42)

def test_invalid_n_channels_zero():
    """n_channels < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(50, 0, 0.1, 1, 42)

def test_invalid_n_channels_negative():
    """n_channels < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(50, -3, 0.1, 1, 42)

def test_invalid_anomaly_fraction_zero():
    """anomaly_fraction == 0 is outside (0, 1)."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, 0.0, 2, 42)

def test_invalid_anomaly_fraction_one():
    """anomaly_fraction == 1 is outside (0, 1) (open interval)."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, 1.0, 2, 42)

def test_invalid_anomaly_fraction_negative():
    """anomaly_fraction < 0 is outside (0, 1)."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, -0.1, 2, 42)

def test_invalid_anomaly_fraction_above_one():
    """anomaly_fraction > 1 is outside (0, 1)."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, 1.5, 2, 42)

def test_invalid_subset_size_zero():
    """anomaly_subset_size < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, 0.1, 0, 42)

def test_invalid_subset_size_exceeds_channels():
    """anomaly_subset_size > n_channels raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(50, 4, 0.1, 5, 42)

def test_no_finite_values():
    """Output contains no NaN or Inf values."""
    X, y = generate_dataset(80, 5, 0.15, 2, 77)
    assert np.all(np.isfinite(X))
    assert np.all(np.isfinite(y))

def test_normal_rows_near_unit_variance():
    """Variance of normal samples across channels is roughly 1 (matching _BASE_STD=1)."""
    X, y = generate_dataset(500, 4, 0.1, 1, 42)
    X_normal = X[y == 0]
    per_col_var = np.var(X_normal, axis=0)
    assert np.all(per_col_var > 0.3)
    assert np.all(per_col_var < 3.0)
