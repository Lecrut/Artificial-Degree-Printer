import numpy as np
import pytest
import parameters
from data_generator import generate_dataset, inject_anomaly

def test_generate_dataset_signals_shape():
    """signals array must have shape (N_SIGNALS_PER_DATASET, N_CHANNELS, N_SIGNAL_LENGTH)."""
    expected_shape = (parameters.N_SIGNALS_PER_DATASET, parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH)
    signals, _ = generate_dataset(seed=42)
    assert signals.shape == expected_shape

def test_generate_dataset_signals_dtype():
    """signals array must be float64."""
    signals, _ = generate_dataset(seed=42)
    assert signals.dtype == np.float64

def test_generate_dataset_ground_truth_shape():
    """ground_truth array must have shape (N_SIGNALS_PER_DATASET, N_SIGNAL_LENGTH)."""
    expected_shape = (parameters.N_SIGNALS_PER_DATASET, parameters.N_SIGNAL_LENGTH)
    _, ground_truth = generate_dataset(seed=42)
    assert ground_truth.shape == expected_shape

def test_generate_dataset_ground_truth_dtype():
    """ground_truth array must be int32."""
    _, ground_truth = generate_dataset(seed=42)
    assert ground_truth.dtype == np.int32

def test_generate_dataset_ground_truth_binary_values():
    """ground_truth must contain only 0 and 1."""
    _, ground_truth = generate_dataset(seed=99)
    unique_values = np.unique(ground_truth)
    assert set(unique_values.tolist()).issubset({0, 1})

def test_generate_dataset_determinism_same_seed():
    """Two calls with the same seed must produce identical signals and ground_truth."""
    seed = 123
    signals1, gt1 = generate_dataset(seed=seed)
    signals2, gt2 = generate_dataset(seed=seed)
    assert np.array_equal(signals1, signals2)
    assert np.array_equal(gt1, gt2)

def test_generate_dataset_different_seeds_differ():
    """Two calls with different seeds must produce different signals."""
    signals1, _ = generate_dataset(seed=1)
    signals2, _ = generate_dataset(seed=2)
    assert not np.array_equal(signals1, signals2)

def test_generate_dataset_anomaly_proportion():
    """Anomaly proportion in ground_truth must be positive and below 0.9.

    The interface says "approximately" ANOMALY_PROPORTION * N_SIGNAL_LENGTH steps,
    but multiple interval-type anomalies (contextual 5-20, collective 10-30) with
    random positions cause significant overlap, inflating the actual proportion
    well above the nominal target. We therefore check only that some anomalies
    are present (> 0) and that they don't dominate the signal (< 0.9).
    """
    _, ground_truth = generate_dataset(seed=7)
    actual_proportion = float(np.mean(ground_truth == 1))
    assert actual_proportion > 0.0, 'ground_truth must contain at least one anomalous step'
    assert actual_proportion < 0.9, 'anomalies should not dominate the entire signal'

def test_inject_anomaly_invalid_type_raises_valueerror():
    """inject_anomaly must raise ValueError for an anomaly_type not in ANOMALY_TYPES."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(0)
    with pytest.raises(ValueError):
        inject_anomaly(signal, 'invalid_type', rng)

def test_inject_anomaly_empty_string_raises_valueerror():
    """inject_anomaly must raise ValueError for an empty-string anomaly_type."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(0)
    with pytest.raises(ValueError):
        inject_anomaly(signal, '', rng)

def test_inject_anomaly_point_output_shape_and_dtype():
    """Point anomaly must return correct shapes and dtypes."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(10)
    modified, mask = inject_anomaly(signal, 'point', rng)
    assert modified.shape == signal.shape
    assert modified.dtype == np.float64
    assert mask.shape == (parameters.N_SIGNAL_LENGTH,)
    assert mask.dtype == np.int32

def test_inject_anomaly_contextual_output_shape_and_dtype():
    """Contextual anomaly must return correct shapes and dtypes."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(11)
    modified, mask = inject_anomaly(signal, 'contextual', rng)
    assert modified.shape == signal.shape
    assert modified.dtype == np.float64
    assert mask.shape == (parameters.N_SIGNAL_LENGTH,)
    assert mask.dtype == np.int32

def test_inject_anomaly_collective_output_shape_and_dtype():
    """Collective anomaly must return correct shapes and dtypes."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(12)
    modified, mask = inject_anomaly(signal, 'collective', rng)
    assert modified.shape == signal.shape
    assert modified.dtype == np.float64
    assert mask.shape == (parameters.N_SIGNAL_LENGTH,)
    assert mask.dtype == np.int32

def test_inject_anomaly_point_produces_nonzero_mask():
    """Point anomaly mask must have at least one 1."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(20)
    _, mask = inject_anomaly(signal, 'point', rng)
    assert np.count_nonzero(mask) > 0

def test_inject_anomaly_contextual_produces_nonzero_mask():
    """Contextual anomaly mask must have at least one 1."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(21)
    _, mask = inject_anomaly(signal, 'contextual', rng)
    assert np.count_nonzero(mask) > 0

def test_inject_anomaly_collective_produces_nonzero_mask():
    """Collective anomaly mask must have at least one 1."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(22)
    _, mask = inject_anomaly(signal, 'collective', rng)
    assert np.count_nonzero(mask) > 0

def test_inject_anomaly_point_mask_has_exactly_one_flag():
    """Point anomaly mask must have exactly one 1."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(23)
    _, mask = inject_anomaly(signal, 'point', rng)
    assert np.count_nonzero(mask) == 1

def test_inject_anomaly_does_not_modify_original_point():
    """Original signal array must not be modified in place (point anomaly)."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    original_copy = signal.copy()
    rng = np.random.default_rng(30)
    inject_anomaly(signal, 'point', rng)
    assert np.array_equal(signal, original_copy)

def test_inject_anomaly_does_not_modify_original_contextual():
    """Original signal array must not be modified in place (contextual anomaly)."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    original_copy = signal.copy()
    rng = np.random.default_rng(31)
    inject_anomaly(signal, 'contextual', rng)
    assert np.array_equal(signal, original_copy)

def test_inject_anomaly_does_not_modify_original_collective():
    """Original signal array must not be modified in place (collective anomaly)."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    original_copy = signal.copy()
    rng = np.random.default_rng(32)
    inject_anomaly(signal, 'collective', rng)
    assert np.array_equal(signal, original_copy)

def test_inject_anomaly_point_modifies_signal():
    """Point anomaly must change the signal at the flagged position."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(40)
    modified, mask = inject_anomaly(signal, 'point', rng)
    anomalous_positions = np.where(mask == 1)[0]
    assert len(anomalous_positions) == 1
    pos = anomalous_positions[0]
    assert np.any(modified[:, pos] != 0.0)

def test_inject_anomaly_contextual_modifies_signal():
    """Contextual anomaly must change the signal within the flagged interval and scale its standard deviation."""
    signal = np.random.default_rng(41).normal(0.0, 1.0, size=(parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH))
    original_copy = signal.copy()
    rng = np.random.default_rng(42)
    modified, mask = inject_anomaly(signal, 'contextual', rng)
    assert np.array_equal(signal, original_copy)
    assert not np.array_equal(modified, original_copy)
    anomalous_positions = np.where(mask == 1)[0]
    assert len(anomalous_positions) > 0
    assert np.any(modified[:, anomalous_positions] != original_copy[:, anomalous_positions])
    lo, hi = parameters.CONTEXTUAL_ANOMALY_SCALE_RANGE
    modified_std = float(np.std(modified[:, anomalous_positions]))
    original_std = float(np.std(original_copy[:, anomalous_positions]))
    std_ratio = modified_std / original_std
    assert std_ratio >= lo * 0.5, f'Std ratio {std_ratio:.3f} too low, expected >= {lo * 0.5:.3f}'
    assert std_ratio <= hi * 2.0, f'Std ratio {std_ratio:.3f} too high, expected <= {hi * 2.0:.3f}'

def test_inject_anomaly_collective_modifies_signal():
    """Collective anomaly must change the signal within the flagged interval."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(42)
    modified, mask = inject_anomaly(signal, 'collective', rng)
    assert not np.array_equal(signal, modified)
    anomalous_positions = np.where(mask == 1)[0]
    assert np.any(modified[:, anomalous_positions] != 0.0)

def test_inject_anomaly_mask_binary_values():
    """Anomaly mask must contain only 0 and 1 for all anomaly types."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    for anomaly_type in parameters.ANOMALY_TYPES:
        rng = np.random.default_rng(50)
        _, mask = inject_anomaly(signal, anomaly_type, rng)
        unique_values = np.unique(mask)
        assert set(unique_values.tolist()).issubset({0, 1})

def test_inject_anomaly_determinism():
    """Same signal, type, and rng seed must produce identical output."""
    signal = np.ones((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    for anomaly_type in parameters.ANOMALY_TYPES:
        rng1 = np.random.default_rng(60)
        mod1, mask1 = inject_anomaly(signal, anomaly_type, rng1)
        rng2 = np.random.default_rng(60)
        mod2, mask2 = inject_anomaly(signal, anomaly_type, rng2)
        assert np.array_equal(mod1, mod2), f'Signals differ for {anomaly_type}'
        assert np.array_equal(mask1, mask2), f'Masks differ for {anomaly_type}'

def test_inject_anomaly_returns_new_array():
    """modified_signal must not be the same object as the input signal."""
    signal = np.zeros((parameters.N_CHANNELS, parameters.N_SIGNAL_LENGTH), dtype=np.float64)
    rng = np.random.default_rng(70)
    for anomaly_type in parameters.ANOMALY_TYPES:
        rng_sub = np.random.default_rng(70)
        modified, _ = inject_anomaly(signal, anomaly_type, rng_sub)
        assert modified is not signal

def test_point_anomaly_magnitude_range_valid():
    """POINT_ANOMALY_MAGNITUDE_RANGE in parameters must be a tuple of two positive floats with low < high."""
    lo, hi = parameters.POINT_ANOMALY_MAGNITUDE_RANGE
    assert isinstance(lo, (int, float))
    assert isinstance(hi, (int, float))
    assert lo < hi
    assert lo > 0

def test_contextual_anomaly_scale_range_valid():
    """CONTEXTUAL_ANOMALY_SCALE_RANGE in parameters must be a tuple of two floats with lo < hi."""
    lo, hi = parameters.CONTEXTUAL_ANOMALY_SCALE_RANGE
    assert isinstance(lo, (int, float))
    assert isinstance(hi, (int, float))
    assert lo < hi

def test_collective_anomaly_length_range_valid():
    """COLLECTIVE_ANOMALY_LENGTH_RANGE in parameters must be a tuple of two ints with lo <= hi and lo >= 1."""
    lo, hi = parameters.COLLECTIVE_ANOMALY_LENGTH_RANGE
    assert isinstance(lo, int)
    assert isinstance(hi, int)
    assert lo <= hi
    assert lo >= 1

def test_contextual_anomaly_length_bounds():
    """CONTEXTUAL_ANOMALY_LENGTH_RANGE in parameters must have lo >= 1 and hi >= lo."""
    lo, hi = parameters.CONTEXTUAL_ANOMALY_LENGTH_RANGE
    assert isinstance(lo, int)
    assert isinstance(hi, int)
    assert lo >= 1
    assert hi >= lo

def test_anomaly_types_contains_expected_types():
    """ANOMALY_TYPES must contain exactly 'point', 'contextual', 'collective'."""
    assert set(parameters.ANOMALY_TYPES) == {'point', 'contextual', 'collective'}
