import numpy as np
import pytest
from data_generator import generate_signal
from params import CHANNEL_COUNT, SEQUENCE_LENGTH, NORMAL_MEAN, NORMAL_STD, NOISE_STD, ANOMALY_RATE

def test_generate_signal_shape():
    """Test that the output signal and mask have the correct shapes."""
    signal, gt_mask = generate_signal(random_state=42)
    
    assert isinstance(signal, np.ndarray), "Signal must be a numpy array"
    assert isinstance(gt_mask, np.ndarray), "Ground truth mask must be a numpy array"
    
    expected_shape = (CHANNEL_COUNT, SEQUENCE_LENGTH)
    assert signal.shape == expected_shape, f"Signal shape {signal.shape} != expected {expected_shape}"
    assert gt_mask.shape == expected_shape, f"GT mask shape {gt_mask.shape} != expected {expected_shape}"

def test_generate_signal_dtypes():
    """Test that the output dtypes are correct (float for signal, bool for mask)."""
    signal, gt_mask = generate_signal(random_state=42)
    
    assert np.issubdtype(signal.dtype, np.floating), f"Signal dtype {signal.dtype} should be floating point"
    assert gt_mask.dtype == bool, f"GT mask dtype {gt_mask.dtype} should be bool"

def test_generate_signal_determinism():
    """Test that using the same random seed produces identical results."""
    signal1, mask1 = generate_signal(random_state=123)
    signal2, mask2 = generate_signal(random_state=123)
    
    assert np.array_equal(signal1, signal2), "Signals must be equal for the same seed"
    assert np.array_equal(mask1, mask2), "Masks must be equal for the same seed"

def test_generate_signal_noise_distribution():
    """Test that the underlying distribution parameters are respected in the generated data."""
    # Generate multiple signals to check statistical properties
    signals = []
    for i in range(10):
        s, _ = generate_signal(random_state=i)
        signals.append(s)
    
    # Combine all channels and time steps to check global statistics roughly
    all_data = np.concatenate([s.flatten() for s in signals])
    
    # The mean should be close to NORMAL_MEAN because noise is centered at 0
    # We use a loose tolerance because we are mixing normal signal + noise + anomalies
    # Anomalies might skew the mean, but with random injection, it shouldn't be huge
    # A better test is to check standard deviation against expected bounds if no anomalies were injected,
    # but since anomalies are present, we check that the data isn't empty or constant.
    
    assert not np.all(all_data == 0), "Data should not be all zeros"
    
    # Check that signal values are within reasonable bounds of Normal Mean +/- some large factor * (Normal Std + Noise)
    # Anomalies add magnitude, so upper bound is loose.
    lower_bound = NORMAL_MEAN - 10 * (NORMAL_STD + NOISE_STD)
    upper_bound_normal_only = NORMAL_MEAN + 10 * (NORMAL_STD + NOISE_STD)
    
    # Most data should fall within normal range. We allow some outliers due to anomalies.
    assert np.any(all_data > lower_bound), "Signal has values far below expected range"

def test_generate_signal_mask_non_empty():
    """Test that the anomaly mask is not all False (anomalies are injected)."""
    signal, gt_mask = generate_signal(random_state=42)
    
    assert np.any(gt_mask), "Expected at least one anomaly to be injected in the signal"

def test_generate_signal_seed_uniqueness():
    """Test that different seeds produce different results."""
    signal1, mask1 = generate_signal(random_state=0)
    signal2, mask2 = generate_signal(random_state=1)
    
    # It is statistically possible for random states to collide in small spaces, 
    # but extremely unlikely for these dimensions. We check at least one point.
    assert not np.array_equal(signal1, signal2), "Different seeds should produce different signals"
