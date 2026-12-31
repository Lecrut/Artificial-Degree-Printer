import numpy as np
import pytest
from data_generator import generate_dataset


class TestGenerateDatasetShapeAndTypes:
    """Tests for output dictionary structure, shapes, and dtypes."""

    def test_returns_dict_with_required_keys(self):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert isinstance(result, dict)
        assert 'X' in result
        assert 'y_true' in result

    def test_X_shape_correct(self):
        result = generate_dataset(
            n_channels=4, n_samples=200, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['X'].shape == (200, 4)

    def test_X_dtype_float64(self):
        result = generate_dataset(
            n_channels=3, n_samples=50, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['X'].dtype == np.float64

    def test_y_true_shape_correct(self):
        result = generate_dataset(
            n_channels=3, n_samples=150, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['y_true'].shape == (150,)

    def test_y_true_dtype_int32(self):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['y_true'].dtype == np.int32

    def test_y_true_binary_values(self):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        unique_vals = set(result['y_true'].tolist())
        assert unique_vals.issubset({0, 1})


class TestGenerateDatasetDeterminism:
    """Tests for reproducibility via the seed parameter."""

    def test_same_seed_produces_identical_X(self):
        kwargs = dict(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=123
        )
        r1 = generate_dataset(**kwargs)
        r2 = generate_dataset(**kwargs)
        assert np.array_equal(r1['X'], r2['X'])

    def test_same_seed_produces_identical_y_true(self):
        kwargs = dict(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=123
        )
        r1 = generate_dataset(**kwargs)
        r2 = generate_dataset(**kwargs)
        assert np.array_equal(r1['y_true'], r2['y_true'])

    def test_different_seeds_produce_different_X(self):
        base = dict(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium'
        )
        r1 = generate_dataset(**base, seed=1)
        r2 = generate_dataset(**base, seed=2)
        assert not np.array_equal(r1['X'], r2['X'])


class TestGenerateDatasetAnomalyRate:
    """Tests for anomaly count proportional to anomaly_rate."""

    def test_anomaly_rate_zero_no_anomalies(self):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.0,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert np.all(result['y_true'] == 0)

    def test_anomaly_count_matches_expected_rate(self):
        n_samples = 200
        anomaly_rate = 0.15
        result = generate_dataset(
            n_channels=3, n_samples=n_samples, anomaly_rate=anomaly_rate,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        expected_count = int(n_samples * anomaly_rate)
        assert int(result['y_true'].sum()) == expected_count

    def test_anomaly_positions_unique(self):
        result = generate_dataset(
            n_channels=3, n_samples=200, anomaly_rate=0.2,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        anomalous_indices = np.where(result['y_true'] == 1)[0]
        assert len(anomalous_indices) == len(set(anomalous_indices.tolist()))

    def test_anomaly_positions_in_range(self):
        result = generate_dataset(
            n_channels=3, n_samples=150, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        anomalous_indices = np.where(result['y_true'] == 1)[0]
        assert np.all(anomalous_indices >= 0)
        assert np.all(anomalous_indices < 150)


class TestGenerateDatasetSeverity:
    """Tests that severity controls anomaly magnitude."""

    def test_high_severity_produces_larger_deviations_than_low(self):
        kwargs = dict(
            n_channels=3, n_samples=200, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', seed=42
        )
        low_res = generate_dataset(severity='low', **kwargs)
        high_res = generate_dataset(severity='high', **kwargs)
        # Compare anomalous sample magnitudes
        low_mask = low_res['y_true'] == 1
        high_mask = high_res['y_true'] == 1
        low_anomalous_data = low_res['X'][low_mask]
        high_anomalous_data = high_res['X'][high_mask]
        # Compute mean absolute deviation from normal samples
        low_normal = low_res['X'][~low_mask]
        high_normal = high_res['X'][~high_mask]
        low_std = np.std(low_normal) + 1e-10
        high_std = np.std(high_normal) + 1e-10
        low_dev = np.mean(np.abs(low_anomalous_data)) / low_std
        high_dev = np.mean(np.abs(high_anomalous_data)) / high_std
        assert high_dev > low_dev

    def test_medium_severity_between_low_and_high(self):
        kwargs = dict(
            n_channels=3, n_samples=200, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', seed=42
        )
        low_res = generate_dataset(severity='low', **kwargs)
        med_res = generate_dataset(severity='medium', **kwargs)
        high_res = generate_dataset(severity='high', **kwargs)

        def anomaly_magnitude(res):
            mask = res['y_true'] == 1
            anomalous_data = res['X'][mask]
            normal_data = res['X'][~mask]
            std = np.std(normal_data) + 1e-10
            return np.mean(np.abs(anomalous_data)) / std

        assert anomaly_magnitude(med_res) >= anomaly_magnitude(low_res)
        assert anomaly_magnitude(high_res) >= anomaly_magnitude(med_res)

    def test_unrecognized_severity_treated_as_medium(self):
        kwargs = dict(
            n_channels=3, n_samples=200, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', seed=42
        )
        med_res = generate_dataset(severity='medium', **kwargs)
        weird_res = generate_dataset(severity='unknown_xyz', **kwargs)
        assert np.array_equal(med_res['X'], weird_res['X'])
        assert np.array_equal(med_res['y_true'], weird_res['y_true'])


class TestGenerateDatasetAnomalyTypes:
    """Tests that different anomaly types produce distinct data patterns."""

    @pytest.mark.parametrize('anomaly_type', [
        'amplitude_spike', 'drift', 'correlation_break', 'impulsive_noise'
    ])
    def test_anomaly_type_accepted(self, anomaly_type):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.1,
            anomaly_type=anomaly_type, severity='high', seed=42
        )
        assert result['X'].shape == (100, 3)
        assert int(result['y_true'].sum()) == 10

    def test_different_anomaly_types_produce_different_data(self):
        base = dict(
            n_channels=3, n_samples=200, anomaly_rate=0.1,
            severity='high', seed=42
        )
        spike_res = generate_dataset(anomaly_type='amplitude_spike', **base)
        drift_res = generate_dataset(anomaly_type='drift', **base)
        assert not np.array_equal(spike_res['X'], drift_res['X'])

    def test_amplitude_spike_has_large_values_at_anomalous_positions(self):
        """Anomalous samples from amplitude_spike have values clearly outside normal range."""
        result = generate_dataset(
            n_channels=3, n_samples=300, anomaly_rate=0.05,
            anomaly_type='amplitude_spike', severity='high', seed=42
        )
        anomalous_mask = result['y_true'] == 1
        normal_mask = result['y_true'] == 0
        anomalous_data = result['X'][anomalous_mask]
        normal_data = result['X'][normal_mask]
        normal_max = np.max(np.abs(normal_data))
        anomalous_max = np.max(np.abs(anomalous_data))
        assert anomalous_max > normal_max

    def test_impulsive_noise_has_high_energy_at_anomalous_positions(self):
        """Anomalous samples from impulsive_noise show high energy spikes."""
        result = generate_dataset(
            n_channels=3, n_samples=300, anomaly_rate=0.05,
            anomaly_type='impulsive_noise', severity='high', seed=42
        )
        anomalous_mask = result['y_true'] == 1
        normal_mask = result['y_true'] == 0
        anomalous_energy = np.mean(result['X'][anomalous_mask] ** 2)
        normal_energy = np.mean(result['X'][normal_mask] ** 2)
        assert anomalous_energy > normal_energy


class TestGenerateDatasetEdgeCases:
    """Tests for edge cases described in the interface."""

    def test_single_channel(self):
        result = generate_dataset(
            n_channels=1, n_samples=100, anomaly_rate=0.1,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['X'].shape == (100, 1)
        assert result['y_true'].shape == (100,)

    def test_large_anomaly_rate(self):
        result = generate_dataset(
            n_channels=3, n_samples=100, anomaly_rate=0.9,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        expected = int(100 * 0.9)
        assert int(result['y_true'].sum()) == expected

    def test_small_dataset(self):
        result = generate_dataset(
            n_channels=2, n_samples=10, anomaly_rate=0.2,
            anomaly_type='amplitude_spike', severity='medium', seed=42
        )
        assert result['X'].shape == (10, 2)
        assert int(result['y_true'].sum()) == 2
