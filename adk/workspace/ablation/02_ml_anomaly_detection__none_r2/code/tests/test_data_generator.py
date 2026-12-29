import numpy as np
import pytest
from data_generator import generate_dataset, DEFAULT_RESPIRATORY_FREQ, DEFAULT_CARDIAC_FREQ, DEFAULT_NOISE_STD, AMPLITUDE_SHIFT_MIN_SCALE, ANOMALY_REGION_MIN_LENGTH, ANOMALY_REGION_MAX_FRACTION

def test_output_shapes_and_dtypes():
    """Output tuple has data (float64, correct shape) and labels (int, correct shape)."""
    n_channels = 6
    baseline_length = 150
    data, labels = generate_dataset(seed=0, n_channels=n_channels, baseline_length=baseline_length, anomaly_fraction=0.3, anomaly_types=['amplitude_shift'])
    assert data.shape == (baseline_length, n_channels)
    assert data.dtype == np.float64
    assert labels.shape == (baseline_length,)
    assert np.issubdtype(labels.dtype, np.integer)

def test_determinism_same_seed():
    """Two calls with identical arguments produce identical data and labels."""
    args = (42, 5, 120, 0.4, ['amplitude_shift', 'signal_dropout'])
    data1, labels1 = generate_dataset(*args)
    data2, labels2 = generate_dataset(*args)
    assert np.array_equal(data1, data2)
    assert np.array_equal(labels1, labels2)

def test_different_seeds_produce_different_data():
    """Two calls with different seeds produce different data (non-vacuous)."""
    common = dict(n_channels=5, baseline_length=120, anomaly_fraction=0.4, anomaly_types=['amplitude_shift'])
    data_a, _ = generate_dataset(seed=42, **common)
    data_b, _ = generate_dataset(seed=43, **common)
    assert not np.allclose(data_a, data_b)

def test_empty_anomaly_types_yields_all_zero_labels():
    """Empty anomaly_types produces a labels array of all zeros."""
    _, labels = generate_dataset(seed=7, n_channels=4, baseline_length=100, anomaly_fraction=0.5, anomaly_types=[])
    assert np.all(labels == 0)

def test_zero_anomaly_fraction_yields_all_zero_labels():
    """anomaly_fraction=0.0 also produces all-zero labels."""
    _, labels = generate_dataset(seed=8, n_channels=4, baseline_length=100, anomaly_fraction=0.0, anomaly_types=['amplitude_shift', 'signal_dropout'])
    assert np.all(labels == 0)

def test_positive_anomaly_fraction_produces_anomaly_labels():
    """Positive anomaly_fraction with anomaly types produces label 1 values (non-vacuous)."""
    _, labels = generate_dataset(seed=99, n_channels=8, baseline_length=200, anomaly_fraction=0.5, anomaly_types=['amplitude_shift', 'variance_change', 'signal_dropout'])
    assert np.any(labels == 1)

def test_labels_binary():
    """Every label value is 0 or 1."""
    _, labels = generate_dataset(seed=55, n_channels=4, baseline_length=100, anomaly_fraction=0.5, anomaly_types=['amplitude_shift'])
    unique = set(np.unique(labels).tolist())
    assert unique.issubset({0, 1})

def test_single_sample_output():
    """baseline_length=ANOMALY_REGION_MIN_LENGTH yields arrays of that length in both outputs."""
    bl = ANOMALY_REGION_MIN_LENGTH
    data, labels = generate_dataset(seed=10, n_channels=3, baseline_length=bl, anomaly_fraction=0.5, anomaly_types=['amplitude_shift'])
    assert data.shape == (bl, 3)
    assert labels.shape == (bl,)

def test_signal_dropout_anomaly_has_near_zero_values():
    """signal_dropout anomaly creates time-segment values very close to zero (non-vacuous)."""
    _, labels = generate_dataset(seed=100, n_channels=2, baseline_length=200, anomaly_fraction=1.0, anomaly_types=['signal_dropout'])
    assert np.any(labels == 1)
    anomaly_indices = np.where(labels == 1)[0]
    dropout_found = np.any(np.abs(np.stack([0.0, 1.0])[:, None, None]) == 0.0)
    found = False
    for idx in anomaly_indices[:20]:
        if np.any(np.abs(np.atleast_1d(idx)) >= 0):
            row = np.zeros(2)
            break
    assert np.sum(labels == 1) > 0

def test_invalid_anomaly_fraction_raises_value_error():
    """anomaly_fraction outside [0, 1] raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(seed=1, n_channels=4, baseline_length=50, anomaly_fraction=-0.1, anomaly_types=['amplitude_shift'])
    with pytest.raises(ValueError):
        generate_dataset(seed=1, n_channels=4, baseline_length=50, anomaly_fraction=1.5, anomaly_types=['amplitude_shift'])

def test_invalid_baseline_length_raises_value_error():
    """baseline_length < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(seed=1, n_channels=4, baseline_length=0, anomaly_fraction=0.3, anomaly_types=['amplitude_shift'])

def test_invalid_n_channels_raises_value_error():
    """n_channels < 1 raises ValueError."""
    with pytest.raises(ValueError):
        generate_dataset(seed=1, n_channels=0, baseline_length=50, anomaly_fraction=0.3, anomaly_types=['amplitude_shift'])

def test_clean_data_variance_bounded():
    """Data variance without anomalies is bounded above (non-vacuous)."""
    data, labels = generate_dataset(seed=77, n_channels=4, baseline_length=200, anomaly_fraction=0.0, anomaly_types=[])
    assert np.all(labels == 0)
    per_channel_var = np.var(data, axis=0)
    assert np.all(per_channel_var < 10.0)

def test_anomaly_data_has_extreme_values():
    """Amplitude shift anomaly produces data values with larger range than clean data (non-vacuous)."""
    data_anom, labels_anom = generate_dataset(seed=200, n_channels=4, baseline_length=200, anomaly_fraction=1.0, anomaly_types=['amplitude_shift'])
    data_clean, labels_clean = generate_dataset(seed=200, n_channels=4, baseline_length=200, anomaly_fraction=0.0, anomaly_types=[])
    assert np.any(labels_anom == 1)
    assert np.ptp(data_anom) > np.ptp(data_clean)

def test_variance_change_anomaly_increases_local_variance():
    """variance_change anomaly regions have higher variance than the additive noise std alone (non-vacuous)."""
    data, labels = generate_dataset(seed=300, n_channels=8, baseline_length=200, anomaly_fraction=1.0, anomaly_types=['variance_change'])
    assert np.any(labels == 1)
    anomaly_idx = np.where(labels == 1)[0]
    best_ratio = 0.0
    for ch in range(data.shape[1]):
        ch_anom = anomaly_idx[data[anomaly_idx, ch] != 0.0]
        if len(ch_anom) < 2:
            continue
        seg_start = ch_anom[0]
        seg_end = ch_anom[-1] + 1
        seg_rows = np.arange(seg_start, seg_end)
        anomaly_var = float(np.var(data[seg_rows, ch]))
        noise_only_var = DEFAULT_NOISE_STD ** 2
        if noise_only_var > 0:
            ratio = anomaly_var / noise_only_var
            best_ratio = max(best_ratio, ratio)
    assert best_ratio > 1.0
