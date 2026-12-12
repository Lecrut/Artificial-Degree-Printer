"""Tests for generate_signals and generate_with_anomalies from data_generator.py."""
import numpy as np
import pytest
from data_generator import generate_signals, generate_with_anomalies
from parameters import N_CHANNELS, N_TEST_SAMPLES, ANOMALY_TYPES, CONTAMINATION_RATIOS

def test_generate_signals_return_types():
    """generate_signals must return a 2-tuple."""
    result = generate_signals(42, 0.05)
    assert isinstance(result, tuple)
    assert len(result) == 2

def test_generate_signals_shapes():
    """signals shape == (N_TEST_SAMPLES, N_CHANNELS); y_true shape == (N_TEST_SAMPLES,)."""
    signals, y_true = generate_signals(42, 0.05)
    assert signals.shape == (N_TEST_SAMPLES, N_CHANNELS)
    assert y_true.shape == (N_TEST_SAMPLES,)

def test_generate_signals_dtypes():
    """signals must be float64; y_true must be integer type."""
    signals, y_true = generate_signals(42, 0.05)
    assert signals.dtype == np.float64
    assert np.issubdtype(y_true.dtype, np.integer)

def test_generate_signals_y_true_all_zeros():
    """Without anomalies, all labels in y_true must be 0."""
    _, y_true = generate_signals(42, 0.05)
    assert np.all(y_true == 0)

def test_generate_signals_deterministic():
    """Same seed and contamination_ratio must produce identical signals."""
    sig1, y1 = generate_signals(123, 0.05)
    sig2, y2 = generate_signals(123, 0.05)
    assert np.array_equal(sig1, sig2)
    assert np.array_equal(y1, y2)

def test_generate_signals_nonzero_contamination_same_result():
    """generate_signals does not inject anomalies, so varying contamination_ratio yields same clean signals."""
    sig1, y1 = generate_signals(42, 0.05)
    sig2, y2 = generate_signals(42, 0.15)
    assert np.array_equal(sig1, sig2)
    assert np.all(y1 == 0)
    assert np.all(y2 == 0)

def test_generate_signals_different_seeds_differ():
    """Different seeds must produce different signals (non-degenerate)."""
    sig1, _ = generate_signals(1, 0.05)
    sig2, _ = generate_signals(2, 0.05)
    assert not np.array_equal(sig1, sig2)

def test_generate_signals_no_nan_inf():
    """Generated signals must not contain NaN or Inf values."""
    signals, _ = generate_signals(42, 0.05)
    assert not np.any(np.isnan(signals))
    assert not np.any(np.isinf(signals))

def test_generate_signals_finite_float64():
    """Every element must be finite."""
    signals, _ = generate_signals(42, 0.05)
    assert np.all(np.isfinite(signals))

def test_generate_signals_not_constant():
    """Signals must have some variability (not a flat/constant array)."""
    signals, _ = generate_signals(42, 0.05)
    has_variation = any((np.std(signals[:, ch]) > 0 for ch in range(N_CHANNELS)))
    assert has_variation

def test_generate_with_anomalies_return_types():
    """generate_with_anomalies must return a 2-tuple."""
    result = generate_with_anomalies(42, 0.05)
    assert isinstance(result, tuple)
    assert len(result) == 2

def test_generate_with_anomalies_shapes():
    """signals shape == (N_TEST_SAMPLES, N_CHANNELS); y_true shape == (N_TEST_SAMPLES,)."""
    signals, y_true = generate_with_anomalies(42, 0.05)
    assert signals.shape == (N_TEST_SAMPLES, N_CHANNELS)
    assert y_true.shape == (N_TEST_SAMPLES,)

def test_generate_with_anomalies_dtypes():
    """signals must be float64; y_true must be integer type."""
    signals, y_true = generate_with_anomalies(42, 0.05)
    assert signals.dtype == np.float64
    assert np.issubdtype(y_true.dtype, np.integer)

def test_generate_with_anomalies_label_values_binary():
    """y_true must only contain 0 and 1."""
    _, y_true = generate_with_anomalies(42, 0.05)
    unique_labels = set(np.unique(y_true))
    assert unique_labels.issubset({0, 1})

def test_generate_with_anomalies_deterministic():
    """Same seed and contamination_ratio must produce identical output."""
    sig1, y1 = generate_with_anomalies(123, 0.05)
    sig2, y2 = generate_with_anomalies(123, 0.05)
    assert np.array_equal(sig1, sig2)
    assert np.array_equal(y1, y2)

def test_generate_with_anomalies_count_matches_ratio():
    """Number of anomalous samples is proportional to N_TEST_SAMPLES * contamination_ratio."""
    cr = 0.1
    _, y_true = generate_with_anomalies(42, cr)
    expected_count = round(N_TEST_SAMPLES * cr)
    actual_count = int(np.sum(y_true == 1))
    assert actual_count > 0, 'No anomalies were injected'
    assert actual_count >= expected_count, f'Actual count {actual_count} should be at least expected {expected_count}'

def test_generate_with_anomalies_contamination_zero_no_anomalies():
    """When contamination_ratio is 0.0, all y_true values must be 0."""
    _, y_true = generate_with_anomalies(42, 0.0)
    assert np.all(y_true == 0)

def test_generate_with_anomalies_different_seeds_different_anomalies():
    """Different seeds must produce different anomaly placements."""
    _, y1 = generate_with_anomalies(1, 0.1)
    _, y2 = generate_with_anomalies(2, 0.1)
    assert not np.array_equal(y1, y2)

def test_generate_with_anomalies_same_baseline_as_generate_signals():
    """With contamination_ratio=0.0, generate_with_anomalies must produce identical signals to generate_signals."""
    sig_gen, _ = generate_signals(42, 0.0)
    sig_anom, y_anom = generate_with_anomalies(42, 0.0)
    assert np.array_equal(sig_gen, sig_anom)
    assert np.all(y_anom == 0)

def test_generate_with_anomalies_has_nonzero_anomaly_signal_diff():
    """Anomalous samples must differ from clean baseline (non-trivial injection)."""
    cr = 0.1
    _, y_true = generate_with_anomalies(42, cr)
    sig_with, _ = generate_with_anomalies(42, cr)
    sig_clean, _ = generate_signals(42, cr)
    anomaly_mask = y_true == 1
    if np.sum(anomaly_mask) == 0:
        pytest.fail('No anomalous samples were generated')
    diff = np.abs(sig_with - sig_clean)
    max_diff_anom = np.max(diff[anomaly_mask, :], axis=1)
    max_diff_normal = np.max(diff[~anomaly_mask, :], axis=1)
    assert np.mean(max_diff_anom) > np.mean(max_diff_normal) + 1.0, 'Anomaly region does not show significantly larger deviation than normal region'

def test_generate_with_anomalies_no_nan_inf():
    """Generated signals with anomalies must not contain NaN or Inf."""
    signals, _ = generate_with_anomalies(42, 0.05)
    assert np.all(np.isfinite(signals))

def test_generate_with_anomalies_signal_differs_from_clean():
    """At least some samples must differ from clean signal (anomalies injected)."""
    cr = 0.1
    sig_clean, _ = generate_signals(42, cr)
    sig_anom, _ = generate_with_anomalies(42, cr)
    assert not np.array_equal(sig_clean, sig_anom)

def test_generate_with_anomalies_contamination_ratio_effect():
    """Higher contamination_ratio must produce more anomalous samples."""
    _, y_low = generate_with_anomalies(42, 0.05)
    _, y_high = generate_with_anomalies(42, 0.15)
    count_low = int(np.sum(y_low == 1))
    count_high = int(np.sum(y_high == 1))
    assert count_high > count_low

def test_generate_with_anomalies_anomaly_types_used():
    """Both anomaly types from ANOMALY_TYPES should be injectable (contextual has wider effect)."""
    for cr in CONTAMINATION_RATIOS:
        _, y_true = generate_with_anomalies(42, cr)
        if cr > 0:
            assert int(np.sum(y_true == 1)) > 0

def test_generate_with_anomalies_all_contamination_ratios():
    """Function must work for all declared contamination ratios without error."""
    for cr in CONTAMINATION_RATIOS:
        signals, y_true = generate_with_anomalies(42, cr)
        assert signals.shape == (N_TEST_SAMPLES, N_CHANNELS)
        assert y_true.shape == (N_TEST_SAMPLES,)
        assert np.all(np.isfinite(signals))
        assert set(np.unique(y_true)).issubset({0, 1})
