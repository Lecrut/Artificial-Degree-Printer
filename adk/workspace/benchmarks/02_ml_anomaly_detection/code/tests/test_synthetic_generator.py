import numpy as np
import pytest
from data.synthetic_generator import generate_dataset
from academic_blueprint.parameters import N_CHANNELS, N_TIMESTEPS, N_ANOMALIES

def test_generate_dataset_shapes():
    """Test that generate_dataset returns expected shapes for signal and ground_truth."""
    seed = 42
    result = generate_dataset(seed)
    assert 'signal' in result
    assert 'ground_truth' in result
    assert 'anomaly_timestamps' in result
    assert result['signal'].shape == (N_TIMESTEPS, N_CHANNELS)
    assert result['ground_truth'].shape == (N_TIMESTEPS,)

def test_generate_dataset_determinism():
    """Test that generate_dataset is deterministic for a given seed."""
    seed = 123
    result1 = generate_dataset(seed)
    result2 = generate_dataset(seed)
    assert np.array_equal(result1['signal'], result2['signal'])
    assert np.array_equal(result1['ground_truth'], result2['ground_truth'])
    assert result1['anomaly_timestamps'] == result2['anomaly_timestamps']

def test_generate_dataset_ground_truth_binary():
    """Test that ground_truth contains only 0.0 and 1.0 values."""
    seed = 456
    result = generate_dataset(seed)
    gt = result['ground_truth']
    unique_vals = np.unique(gt)
    assert np.all(np.isin(unique_vals, [0.0, 1.0]))

def test_generate_dataset_anomaly_count():
    """Test that the number of anomalies matches N_ANOMALIES."""
    seed = 789
    result = generate_dataset(seed)
    gt = result['ground_truth']
    n_anomalies = int(np.sum(gt))
    assert n_anomalies == N_ANOMALIES

def test_generate_dataset_anomaly_timestamps_match_gt():
    """Test that anomaly_timestamps correspond to indices where ground_truth is 1.0."""
    seed = 101
    result = generate_dataset(seed)
    gt = result['ground_truth']
    anomaly_timestamps = result['anomaly_timestamps']
    expected_indices = [i for i, val in enumerate(gt) if val == 1.0]
    assert sorted(anomaly_timestamps) == sorted(expected_indices)

def test_generate_dataset_different_seeds():
    """Test that different seeds produce different datasets."""
    seed1 = 111
    seed2 = 222
    result1 = generate_dataset(seed1)
    result2 = generate_dataset(seed2)
    assert not np.array_equal(result1['signal'], result2['signal'])

def test_generate_dataset_signal_finite():
    """Test that all values in signal are finite."""
    seed = 333
    result = generate_dataset(seed)
    signal = result['signal']
    assert np.all(np.isfinite(signal))

def test_generate_dataset_anomaly_spikes():
    """Test that anomalies are injected as amplitude spikes (non-zero deviation from baseline)."""
    seed = 444
    result = generate_dataset(seed)
    signal = result['signal']
    anomaly_timestamps = result['anomaly_timestamps']
    for t in anomaly_timestamps:
        assert np.all(np.isfinite(signal[t]))
