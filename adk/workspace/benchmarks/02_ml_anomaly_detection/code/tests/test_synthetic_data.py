import numpy as np
from academic_blueprint.parameters import N_SAMPLES, N_CHANNELS, N_ANOMALIES
from src.synthetic_data import generate_data


def test_generate_data_shapes_and_types():
    """Test that generate_data returns the correct shapes and types."""
    data, ground_truth = generate_data(seed=42)

    assert len(data) == N_SAMPLES
    assert len(ground_truth) == N_SAMPLES

    for i in range(N_SAMPLES):
        assert len(data[i]) == N_CHANNELS
        for j in range(N_CHANNELS):
            assert isinstance(data[i][j], float)
            
        assert len(ground_truth[i]) == N_CHANNELS
        for j in range(N_CHANNELS):
            assert isinstance(ground_truth[i][j], int)


def test_generate_data_determinism():
    """Test that two calls with the same seed produce identical results."""
    data1, gt1 = generate_data(seed=42)
    data2, gt2 = generate_data(seed=42)

    for i in range(N_SAMPLES):
        for j in range(N_CHANNELS):
            assert data1[i][j] == data2[i][j]
            assert gt1[i][j] == gt2[i][j]


def test_generate_data_anomaly_count():
    """Test that the number of anomalies matches N_ANOMALIES in the ground truth."""
    _, ground_truth = generate_data(seed=42)
    
    total_anomalies = sum(sum(row) for row in ground_truth)
    # Each anomaly is a time-step, but injected in a random subset of channels.
    # The docstring says: "anomalies are located at N_ANOMALIES randomly selected time-steps".
    # So the number of time-steps with at least one anomaly should be N_ANOMALIES.
    anomalous_steps = sum(1 for row in ground_truth if sum(row) > 0)
    assert anomalous_steps == N_ANOMALIES


def test_ground_truth_values_binary():
    """Test that ground truth values are only 0 or 1."""
    _, ground_truth = generate_data(seed=42)
    
    for row in ground_truth:
        for val in row:
            assert val in [0, 1]
