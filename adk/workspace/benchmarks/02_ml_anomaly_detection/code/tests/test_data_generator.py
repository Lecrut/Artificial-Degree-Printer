import numpy as np
import pytest
from data_generator import (
    generate_normal_signal,
    inject_anomalies,
    ANOMALY_LABEL_NORMAL,
    ANOMALY_LABEL_ANOMALY,
    SPIKE_MAGNITUDE_RANGE,
    LEVEL_SHIFT_MAGNITUDE_RANGE,
    DRIFT_MAGNITUDE_RANGE,
    DROPOUT_MIN_DURATION,
    DROPOUT_MAX_DURATION,
    DRIFT_MIN_DURATION,
    DRIFT_MAX_DURATION,
    LEVEL_SHIFT_MIN_DURATION,
    LEVEL_SHIFT_MAX_DURATION,
)


# --- Constants type checks ---

def test_constants_types():
    assert isinstance(ANOMALY_LABEL_NORMAL, int)
    assert isinstance(ANOMALY_LABEL_ANOMALY, int)
    assert ANOMALY_LABEL_NORMAL != ANOMALY_LABEL_ANOMALY
    assert isinstance(SPIKE_MAGNITUDE_RANGE, tuple) and len(SPIKE_MAGNITUDE_RANGE) == 2
    assert isinstance(DROPOUT_MIN_DURATION, int)
    assert isinstance(DROPOUT_MAX_DURATION, int)
    assert isinstance(DRIFT_MIN_DURATION, int)
    assert isinstance(DRIFT_MAX_DURATION, int)
    assert isinstance(LEVEL_SHIFT_MIN_DURATION, int)
    assert isinstance(LEVEL_SHIFT_MAX_DURATION, int)


# --- generate_normal_signal tests ---

def test_generate_normal_signal_shape():
    n_channels, n_samples = 4, 500
    signal, labels = generate_normal_signal(n_channels=n_channels, n_samples=n_samples)
    assert signal.shape == (n_channels, n_samples)
    assert labels.shape == (n_samples,)


def test_generate_normal_signal_labels_all_normal():
    signal, labels = generate_normal_signal(n_channels=2, n_samples=300)
    assert np.all(labels == ANOMALY_LABEL_NORMAL)


def test_generate_normal_signal_dtype():
    signal, labels = generate_normal_signal(n_channels=2, n_samples=100)
    assert signal.dtype == np.float64
    assert np.issubdtype(labels.dtype, np.integer)


def test_generate_normal_signal_deterministic():
    s1, l1 = generate_normal_signal(n_channels=3, n_samples=200, seed=42)
    s2, l2 = generate_normal_signal(n_channels=3, n_samples=200, seed=42)
    assert np.array_equal(s1, s2)
    assert np.array_equal(l1, l2)


def test_generate_normal_signal_different_seeds():
    s1, _ = generate_normal_signal(n_channels=2, n_samples=500, seed=1)
    s2, _ = generate_normal_signal(n_channels=2, n_samples=500, seed=2)
    assert not np.array_equal(s1, s2)


def test_generate_normal_signal_statistical_properties():
    """Signal channels should have mean near 0 and std near 1."""
    n_channels, n_samples = 4, 3000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=10)
    for ch in range(n_channels):
        assert abs(np.mean(signal[ch])) < 0.5, "Mean should be approximately 0"
        assert 0.3 < np.std(signal[ch]) < 2.0, "Std should be approximately 1"


# --- inject_anomalies tests ---

def test_inject_anomalies_does_not_mutate_input():
    signal, _ = generate_normal_signal(n_channels=2, n_samples=500, seed=7)
    original = signal.copy()
    inject_anomalies(signal, ['spike'], n_anomalies=5, seed=0)
    assert np.array_equal(signal, original), "Input signal must not be mutated"


def test_inject_anomalies_shapes():
    signal, _ = generate_normal_signal(n_channels=3, n_samples=500, seed=1)
    modified, labels = inject_anomalies(signal, ['spike', 'dropout'], n_anomalies=5, seed=0)
    assert modified.shape == signal.shape
    assert labels.shape == (signal.shape[1],)
    assert np.issubdtype(labels.dtype, np.integer)


def test_inject_anomalies_labels_valid_values():
    signal, _ = generate_normal_signal(n_channels=2, n_samples=400, seed=3)
    _, labels = inject_anomalies(signal, ['spike', 'dropout', 'drift', 'level_shift'], n_anomalies=10, seed=0)
    unique = set(np.unique(labels))
    assert unique.issubset({ANOMALY_LABEL_NORMAL, ANOMALY_LABEL_ANOMALY})


def test_inject_anomalies_zero_anomalies_no_change():
    signal, orig_labels = generate_normal_signal(n_channels=2, n_samples=300, seed=5)
    modified, labels = inject_anomalies(signal, ['spike'], n_anomalies=0, seed=0)
    assert np.array_equal(signal, modified)
    assert np.all(labels == ANOMALY_LABEL_NORMAL)


def test_inject_anomalies_empty_types_no_change():
    signal, _ = generate_normal_signal(n_channels=2, n_samples=300, seed=5)
    modified, labels = inject_anomalies(signal, [], n_anomalies=10, seed=0)
    assert np.array_equal(signal, modified)
    assert np.all(labels == ANOMALY_LABEL_NORMAL)


def test_inject_anomalies_deterministic():
    signal, _ = generate_normal_signal(n_channels=2, n_samples=500, seed=8)
    m1, l1 = inject_anomalies(signal, ['spike', 'drift'], n_anomalies=5, seed=42)
    m2, l2 = inject_anomalies(signal, ['spike', 'drift'], n_anomalies=5, seed=42)
    assert np.array_equal(m1, m2)
    assert np.array_equal(l1, l2)


def test_inject_anomalies_spike_detectable():
    """After injecting spikes, there should be samples that differ significantly from a normal signal."""
    n_channels, n_samples = 2, 1000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=11)
    modified, labels = inject_anomalies(signal, ['spike'], n_anomalies=20, seed=99)
    # Labels should have some anomalies marked
    assert np.sum(labels == ANOMALY_LABEL_ANOMALY) > 0
    # The modified signal must differ from the original
    diff_mask = np.abs(modified - signal) > 1.0
    assert np.any(diff_mask)


def test_inject_anomalies_dropout_produces_zeros():
    """Dropout anomaly replaces samples with zeros."""
    n_channels, n_samples = 2, 1000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=12)
    modified, labels = inject_anomalies(signal, ['dropout'], n_anomalies=5, seed=55)
    assert np.sum(labels == ANOMALY_LABEL_ANOMALY) > 0
    # At least some samples in the modified signal should be exactly zero
    zero_in_modified = np.any(modified == 0.0)
    assert zero_in_modified


def test_inject_anomalies_level_shift_detectable():
    """Level shift creates a detectable offset from baseline."""
    n_channels, n_samples = 2, 2000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=13)
    modified, labels = inject_anomalies(signal, ['level_shift'], n_anomalies=5, seed=77)
    assert np.sum(labels == ANOMALY_LABEL_ANOMALY) > 0
    # The modified signal must differ from the original
    assert not np.array_equal(signal, modified)
    # Check that the magnitude of differences is at least in the expected range
    diff = np.abs(modified - signal)
    max_diff = np.max(diff)
    assert max_diff >= LEVEL_SHIFT_MAGNITUDE_RANGE[0] * 0.5


def test_inject_anomalies_drift_detectable():
    """Drift creates a linear ramp that is detectable."""
    n_channels, n_samples = 2, 2000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=14)
    modified, labels = inject_anomalies(signal, ['drift'], n_anomalies=5, seed=88)
    assert np.sum(labels == ANOMALY_LABEL_ANOMALY) > 0
    assert not np.array_equal(signal, modified)
    # Drift should produce differences up to DRIFT_MAGNITUDE_RANGE magnitude
    diff = np.abs(modified - signal)
    max_diff = np.max(diff)
    assert max_diff >= DRIFT_MAGNITUDE_RANGE[0] * 0.3


def test_inject_anomalies_spike_magnitude_in_range():
    """Spike magnitude should be within SPIKE_MAGNITUDE_RANGE."""
    n_channels, n_samples = 2, 1000
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=15)
    modified, labels = inject_anomalies(signal, ['spike'], n_anomalies=10, seed=100)
    assert np.sum(labels == ANOMALY_LABEL_ANOMALY) > 0
    diff = np.abs(modified - signal)
    # At least one spike should have magnitude in the expected range
    max_diff = np.max(diff)
    assert max_diff >= SPIKE_MAGNITUDE_RANGE[0] * 0.8


def test_inject_anomalies_anomaly_span_within_bounds():
    """All anomalies must fit within signal bounds."""
    n_channels, n_samples = 2, 200
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=16)
    modified, labels = inject_anomalies(
        signal, ['spike', 'dropout', 'drift', 'level_shift'],
        n_anomalies=10, seed=200
    )
    anomaly_indices = np.where(labels == ANOMALY_LABEL_ANOMALY)[0]
    if len(anomaly_indices) > 0:
        assert np.min(anomaly_indices) >= 0
        assert np.max(anomaly_indices) < n_samples


def test_inject_anomalies_short_signal_reduced_count():
    """When signal is shorter than max anomaly duration, fewer anomalies may fit."""
    n_channels, n_samples = 2, 30  # shorter than DRIFT_MAX_DURATION
    signal, _ = generate_normal_signal(n_channels=n_channels, n_samples=n_samples, seed=17)
    modified, labels = inject_anomalies(
        signal, ['drift'],
        n_anomalies=100, seed=300
    )
    # Should not crash; output shape must still be correct
    assert modified.shape == (n_channels, n_samples)
    assert labels.shape == (n_samples,)
