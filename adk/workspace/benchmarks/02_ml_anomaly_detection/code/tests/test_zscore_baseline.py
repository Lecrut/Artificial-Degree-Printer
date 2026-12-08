import numpy as np
import pytest
from academic_blueprint.parameters import N_CHANNELS, N_TIMESTEPS, Z_THRESHOLD
from src.zscore_baseline import ZScoreDetector


def test_initialization_computes_statistics() -> None:
    """Test that __init__ correctly computes means and stds from training data."""
    # Create data with known statistics
    data = []
    for _ in range(2):
        sample = np.zeros((N_TIMESTEPS, N_CHANNELS))
        sample[:, 0] = 1.0  # Mean 1, std 0 for channel 0
        sample[:, 1] = [0.0, 2.0] * (N_TIMESTEPS // 2) # Mean 1, std 1 for channel 1
        data.append(sample)
    
    detector = ZScoreDetector(data)
    
    # Check shapes
    assert detector.means.shape == (N_CHANNELS,)
    assert detector.stds.shape == (N_CHANNELS,)
    
    # Check values
    # Channel 0: all 1.0, mean=1.0, std=0 -> should be 1.0 due to zero handling
    assert np.isclose(detector.means[0], 1.0)
    assert np.isclose(detector.stds[0], 1.0)
    
    # Channel 1: alternating 0, 2. Mean=1.0. Var = E[(X-1)^2] = E[1] = 1. Std=1.0
    assert np.isclose(detector.means[1], 1.0)
    assert np.isclose(detector.stds[1], 1.0)


def test_zero_std_handling() -> None:
    """Test that zero standard deviation is replaced by 1.0."""
    data = [np.ones((N_TIMESTEPS, N_CHANNELS))]
    detector = ZScoreDetector(data)
    
    assert np.allclose(detector.stds, 1.0)
    assert np.allclose(detector.means, 1.0)


def test_predict_normal_data() -> None:
    """Test that normal data (within threshold) is labeled as 0."""
    data = []
    for _ in range(10):
        data.append(np.zeros((N_TIMESTEPS, N_CHANNELS)))
        data.append(np.ones((N_TIMESTEPS, N_CHANNELS)))
    
    # Mix of 0s and 1s
    # Means for each channel: 0.5
    # Std for each channel: 0.5
    detector = ZScoreDetector(data)
    
    # Test data with small variations well within Z_THRESHOLD
    test_data = [np.full((N_TIMESTEPS, N_CHANNELS), 0.5 + 0.1)] 
    # Z-score = (0.6 - 0.5) / 0.5 = 0.2
    # Assuming Z_THRESHOLD is typically > 1 (e.g. 3.0), this should be 0
    
    predictions = detector.predict(test_data)
    assert isinstance(predictions, list)
    assert len(predictions) == 1
    
    pred = predictions[0]
    # Interface says "list of lists" but docstring in spec for predict says 
    # "Returns a list of lists, where each inner list has length N_TIMESTEPS and contains integers"
    # However, previous tests in existing_content treated return as list of np.ndarrays.
    # Let's check the interface again: "Returns a list of lists..."
    # But `means` and `stds` are np.ndarrays.
    # If it returns list of lists, elements are ints.
    # If it returns list of np.ndarrays, elements are np.ints.
    # Let's be robust to both if possible, or check the specific type.
    # The spec says: "Returns a list of lists". 
    # Let's assume it might return np.ndarrays for efficiency or strictly lists.
    # Let's just check the values.
    
    # If it's a list of lists:
    if isinstance(pred, list):
        assert len(pred) == N_TIMESTEPS
        assert all(v == 0 for v in pred)
    elif isinstance(pred, np.ndarray):
        assert pred.shape == (N_TIMESTEPS,)
        assert np.all(pred == 0)
    else:
        # Fallback to checking iterables
        assert len(pred) == N_TIMESTEPS
        assert all(v == 0 for v in pred)


def test_predict_detects_anomaly() -> None:
    """Test that an obvious anomaly is detected as 1."""
    data = []
    for _ in range(10):
        data.append(np.zeros((N_TIMESTEPS, N_CHANNELS)))
        data.append(np.ones((N_TIMESTEPS, N_CHANNELS)))
        
    detector = ZScoreDetector(data)
    # Means: 0.5, Stds: 0.5
    
    # Create an anomaly: Value 10.0
    # Z-score = (10.0 - 0.5) / 0.5 = 19.0
    # This is definitely > Z_THRESHOLD (usually 3.0)
    
    test_sample = np.full((N_TIMESTEPS, N_CHANNELS), 0.5)
    test_sample[0, 0] = 10.0  # Anomaly at first timestep, channel 0
    
    predictions = detector.predict([test_sample])
    pred = predictions[0]
    
    # Check type agnostic extraction of value at index 0
    if isinstance(pred, list):
        val = pred[0]
    else:
        val = pred[0].item() if hasattr(pred[0], 'item') else pred[0]
        
    assert val == 1

    # Check that the rest are 0 (assuming threshold is high enough that 0.5 doesn't trigger)
    # Z-score for 0.5 is 0. So it should be 0.
    if isinstance(pred, list):
        for i in range(1, N_TIMESTEPS):
            assert pred[i] == 0
    else:
        for i in range(1, N_TIMESTEPS):
            v = pred[i].item() if hasattr(pred[i], 'item') else pred[i]
            assert v == 0


def test_predict_multiple_anomalies_in_channels() -> None:
    """Test that anomalies in different channels are detected."""
    data = []
    for _ in range(10):
        data.append(np.zeros((N_TIMESTEPS, N_CHANNELS)))
        data.append(np.ones((N_TIMESTEPS, N_CHANNELS)))
    
    detector = ZScoreDetector(data)
    
    # Anomaly in channel 1
    test_sample = np.full((N_TIMESTEPS, N_CHANNELS), 0.5)
    test_sample[0, 1] = 100.0 
    
    predictions = detector.predict([test_sample])
    pred = predictions[0]
    
    if isinstance(pred, list):
        assert pred[0] == 1
    else:
        v = pred[0].item() if hasattr(pred[0], 'item') else pred[0]
        assert v == 1
        
    # Anomaly in channel -1 (last)
    if N_CHANNELS > 1:
        test_sample2 = np.full((N_TIMESTEPS, N_CHANNELS), 0.5)
        test_sample2[0, -1] = 100.0
        predictions2 = detector.predict([test_sample2])
        pred2 = predictions2[0]
        if isinstance(pred2, list):
            assert pred2[0] == 1
        else:
            v2 = pred2[0].item() if hasattr(pred2[0], 'item') else pred2[0]
            assert v2 == 1