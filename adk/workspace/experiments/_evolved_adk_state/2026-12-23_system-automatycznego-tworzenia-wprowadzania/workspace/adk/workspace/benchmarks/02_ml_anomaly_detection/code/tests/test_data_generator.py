import numpy as np
import pytest
from data_generator import ANOMALY_TYPES, generate_dataset


def test_anomaly_types_constant():
    assert isinstance(ANOMALY_TYPES, list)
    assert set(ANOMALY_TYPES) == {'point', 'drift', 'correlation'}


def test_generate_dataset_shapes_and_dtypes():
    rng = np.random.default_rng(42)
    data, labels, anomaly_locations = generate_dataset(
        n_channels=4, n_time_steps=50, n_normal_samples=100,
        anomaly_ratio=0.2, anomaly_type='point', rng=rng)
    expected_anomalies = int(100 * 0.2 / (1 + 0.2))
    expected_total = 100 + expected_anomalies
    expected_data_len = expected_total * 50
    assert isinstance(data, list)
    assert len(data) == expected_data_len
    assert all(isinstance(row, tuple) and len(row) == 4 for row in data)
    assert isinstance(labels, list)
    assert len(labels) == expected_data_len
    assert all(isinstance(v, int) for v in labels)
    assert sum(labels) == expected_anomalies
    assert labels.count(0) == expected_data_len - expected_anomalies
    assert isinstance(anomaly_locations, list)
    assert len(anomaly_locations) == expected_anomalies


def test_reproducibility_same_rng_state():
    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)
    d1, l1, a1 = generate_dataset(3, 40, 60, 0.3, 'drift', rng1)
    d2, l2, a2 = generate_dataset(3, 40, 60, 0.3, 'drift', rng2)
    assert d1 == d2
    assert l1 == l2
    assert a1 == a2


def test_zero_anomaly_ratio_no_anomalies():
    rng = np.random.default_rng(7)
    data, labels, anomaly_locations = generate_dataset(
        n_channels=3, n_time_steps=30, n_normal_samples=50,
        anomaly_ratio=0.0, anomaly_type='point', rng=rng)
    assert len(data) == 50 * 30
    assert all(v == 0 for v in labels)
    assert anomaly_locations == []


def test_anomalous_samples_differ_from_normal():
    rng = np.random.default_rng(99)
    n_channels = 3
    n_time_steps = 100
    n_normal = 80
    anomaly_ratio = 0.5
    data, labels, anomaly_locations = generate_dataset(
        n_channels=n_channels, n_time_steps=n_time_steps,
        n_normal_samples=n_normal, anomaly_ratio=anomaly_ratio,
        anomaly_type='point', rng=rng)
    expected_anomalies = int(n_normal * anomaly_ratio / (1 + anomaly_ratio))
    assert len(anomaly_locations) == expected_anomalies
    all_anomalous_indices = set()
    for loc_tuple in anomaly_locations:
        assert isinstance(loc_tuple, tuple)
        assert len(loc_tuple) >= 1
        for idx in loc_tuple:
            assert isinstance(idx, int)
            assert 0 <= idx < len(data)
            assert labels[idx] == 1
            all_anomalous_indices.add(idx)
    for idx in range(len(data)):
        if idx not in all_anomalous_indices:
            assert labels[idx] == 0
    assert len(all_anomalous_indices) == sum(labels)
    normal_vals = [float(np.mean(data[i])) for i in range(len(data)) if labels[i] == 0]
    anomalous_vals = [float(np.mean(data[i])) for i in range(len(data)) if labels[i] == 1]
    assert np.mean(normal_vals) != pytest.approx(np.mean(anomalous_vals), abs=5.0)


def test_invalid_anomaly_type_raises_value_error():
    rng = np.random.default_rng(0)
    with pytest.raises(ValueError):
        generate_dataset(3, 30, 50, 0.2, 'invalid_type', rng)


def test_correlation_requires_at_least_two_channels():
    rng = np.random.default_rng(0)
    with pytest.raises(ValueError):
        generate_dataset(1, 30, 50, 0.2, 'correlation', rng)


def test_point_anomaly_has_exactly_one_label_per_sample():
    rng = np.random.default_rng(55)
    n_channels = 2
    n_time_steps = 60
    n_normal = 40
    anomaly_ratio = 0.4
    data, labels, anomaly_locations = generate_dataset(
        n_channels=n_channels, n_time_steps=n_time_steps,
        n_normal_samples=n_normal, anomaly_ratio=anomaly_ratio,
        anomaly_type='point', rng=rng)
    expected_anomalies = int(n_normal * anomaly_ratio / (1 + anomaly_ratio))
    assert len(anomaly_locations) == expected_anomalies
    for loc_tuple in anomaly_locations:
        assert isinstance(loc_tuple, tuple)
        assert len(loc_tuple) == 1
    assert sum(labels) == expected_anomalies


def test_drift_and_correlation_multiple_labels_per_sample():
    for anomaly_type in ['drift', 'correlation']:
        rng = np.random.default_rng(200)
        n_channels = 3
        n_time_steps = 50
        n_normal = 40
        anomaly_ratio = 0.4
        data, labels, anomaly_locations = generate_dataset(
            n_channels=n_channels, n_time_steps=n_time_steps,
            n_normal_samples=n_normal, anomaly_ratio=anomaly_ratio,
            anomaly_type=anomaly_type, rng=rng)
        expected_anomalies = int(n_normal * anomaly_ratio / (1 + anomaly_ratio))
        assert len(anomaly_locations) == expected_anomalies
        for loc_tuple in anomaly_locations:
            assert isinstance(loc_tuple, tuple)
            assert len(loc_tuple) >= 2
        assert sum(labels) >= expected_anomalies * 2


def test_sample_major_ordering_and_channel_count():
    rng = np.random.default_rng(77)
    n_channels = 5
    n_time_steps = 20
    n_normal = 30
    anomaly_ratio = 0.2
    data, labels, anomaly_locations = generate_dataset(
        n_channels=n_channels, n_time_steps=n_time_steps,
        n_normal_samples=n_normal, anomaly_ratio=anomaly_ratio,
        anomaly_type='drift', rng=rng)
    total_samples = n_normal + len(anomaly_locations)
    assert len(data) == total_samples * n_time_steps
    for i in range(len(data)):
        assert len(data[i]) == n_channels
        for val in data[i]:
            assert isinstance(float(val), float)
    for loc_tuple in anomaly_locations:
        for idx in loc_tuple:
            sample_id = idx // n_time_steps
            assert 0 <= sample_id < total_samples
            timestep_in_sample = idx % n_time_steps
            assert 0 <= timestep_in_sample < n_time_steps
