import numpy as np
import pytest
from data_generator import generate_dataset, inject_anomalies

class TestGenerateDatasetShapeAndType:

    def test_output_tuple_length_is_three(self):
        result = generate_dataset(3, 100, 0.1, ['spike'], seed=42)
        assert len(result) == 3

    def test_data_shape(self):
        data, labels, type_labels = generate_dataset(4, 200, 0.15, ['spike'], seed=1)
        assert data.shape == (200, 4)

    def test_labels_shape(self):
        data, labels, type_labels = generate_dataset(3, 150, 0.1, ['spike'], seed=2)
        assert labels.shape == (150,)

    def test_type_labels_shape(self):
        data, labels, type_labels = generate_dataset(5, 100, 0.2, ['spike'], seed=3)
        assert type_labels.shape == (100,)

    def test_data_dtype_is_float64(self):
        data, _, _ = generate_dataset(3, 50, 0.1, ['spike'], seed=4)
        assert data.dtype == np.float64

    def test_labels_dtype_is_integer(self):
        _, labels, _ = generate_dataset(3, 50, 0.1, ['spike'], seed=5)
        assert np.issubdtype(labels.dtype, np.integer)

    def test_type_labels_dtype_is_integer(self):
        _, _, type_labels = generate_dataset(3, 50, 0.1, ['spike'], seed=6)
        assert np.issubdtype(type_labels.dtype, np.integer)

class TestGenerateDatasetDeterminism:

    def test_same_seed_produces_identical_output(self):
        r1 = generate_dataset(3, 100, 0.1, ['spike', 'drift'], seed=99)
        r2 = generate_dataset(3, 100, 0.1, ['spike', 'drift'], seed=99)
        assert np.array_equal(r1[0], r2[0])
        assert np.array_equal(r1[1], r2[1])
        assert np.array_equal(r1[2], r2[2])

    def test_different_seed_produces_different_data(self):
        r1 = generate_dataset(3, 100, 0.1, ['spike'], seed=11)
        r2 = generate_dataset(3, 100, 0.1, ['spike'], seed=22)
        assert not np.array_equal(r1[0], r2[0])

class TestGenerateDatasetLabels:

    def test_labels_are_binary(self):
        _, labels, _ = generate_dataset(3, 200, 0.1, ['spike'], seed=7)
        unique = set(np.unique(labels).tolist())
        assert unique.issubset({0, 1})

    def test_type_labels_contain_valid_values(self):
        _, _, type_labels = generate_dataset(3, 200, 0.1, ['spike', 'correlated'], seed=8)
        unique = set(np.unique(type_labels).tolist())
        assert unique.issubset({0, 1, 2, 3})

    def test_anomaly_count_matches_fraction(self):
        frac = 0.1
        n_timesteps = 200
        _, labels, _ = generate_dataset(3, n_timesteps, frac, ['spike'], seed=10)
        n_anomalous = int(np.sum(labels == 1))
        expected = int(np.floor(n_timesteps * frac))
        assert n_anomalous >= expected
        assert n_anomalous <= n_timesteps

    def test_anomalies_actually_present(self):
        _, labels, _ = generate_dataset(3, 200, 0.2, ['spike', 'drift'], seed=12)
        assert np.sum(labels == 1) > 0

    def test_nonzero_anomaly_fraction_produces_nonzero_type_labels(self):
        _, _, type_labels = generate_dataset(4, 300, 0.15, ['spike', 'correlated', 'drift'], seed=13)
        assert np.any(type_labels != 0)

    def test_anomalies_distributed_evenly_across_types(self):
        types = ['spike', 'correlated', 'drift']
        _, _, type_labels = generate_dataset(5, 500, 0.3, types, seed=14)
        total_anomalous = int(np.sum(type_labels != 0))
        counts = []
        for t in types:
            code = {'spike': 1, 'correlated': 2, 'drift': 3}[t]
            counts.append(int(np.sum(type_labels == code)))
        max_c = max(counts)
        min_c = min(counts)
        assert max_c <= 5 * min_c + 1

class TestInjectAnomalies:

    def test_returns_same_array_reference(self):
        data = np.zeros((100, 3), dtype=np.float64)
        rng = np.random.default_rng(42)
        result, _, _ = inject_anomalies(data, 0.1, ['spike'], rng)
        assert result is data

    def test_modifies_input_array_in_place(self):
        data = np.zeros((100, 3), dtype=np.float64)
        rng = np.random.default_rng(55)
        inject_anomalies(data, 0.2, ['spike'], rng)
        assert np.any(data != 0.0)

    def test_labels_shape(self):
        data = np.zeros((150, 4), dtype=np.float64)
        rng = np.random.default_rng(66)
        _, labels, type_labels = inject_anomalies(data, 0.1, ['spike'], rng)
        assert labels.shape == (150,)
        assert type_labels.shape == (150,)

    def test_labels_are_binary(self):
        data = np.ones((200, 3), dtype=np.float64)
        rng = np.random.default_rng(77)
        _, labels, type_labels = inject_anomalies(data, 0.15, ['spike'], rng)
        unique = set(np.unique(labels).tolist())
        assert unique.issubset({0, 1})

    def test_type_labels_valid_values(self):
        data = np.ones((200, 3), dtype=np.float64)
        rng = np.random.default_rng(88)
        _, _, type_labels = inject_anomalies(data, 0.1, ['spike', 'correlated'], rng)
        unique = set(np.unique(type_labels).tolist())
        assert unique.issubset({0, 1, 2, 3})

    def test_anomaly_count_matches_fraction(self):
        frac = 0.1
        n_timesteps = 200
        data = np.zeros((n_timesteps, 3), dtype=np.float64)
        rng = np.random.default_rng(99)
        _, labels, _ = inject_anomalies(data, frac, ['spike'], rng)
        n_anomalous = int(np.sum(labels == 1))
        expected = int(np.floor(n_timesteps * frac))
        assert n_anomalous >= expected
        assert n_anomalous <= n_timesteps

    def test_anomalies_actually_present(self):
        data = np.ones((200, 3), dtype=np.float64) * 5.0
        rng = np.random.default_rng(100)
        _, labels, _ = inject_anomalies(data, 0.2, ['spike', 'drift'], rng)
        assert np.sum(labels == 1) > 0

    def test_nonzero_anomaly_fraction_produces_nonzero_type_labels(self):
        data = np.ones((300, 4), dtype=np.float64) * 2.0
        rng = np.random.default_rng(101)
        _, _, type_labels = inject_anomalies(data, 0.15, ['spike', 'correlated', 'drift'], rng)
        assert np.any(type_labels != 0)

    def test_reproducibility_with_same_rng_seed(self):
        d1 = np.zeros((100, 3), dtype=np.float64)
        d2 = np.zeros((100, 3), dtype=np.float64)
        r1, l1, tl1 = inject_anomalies(d1, 0.1, ['spike', 'drift'], np.random.default_rng(123))
        r2, l2, tl2 = inject_anomalies(d2, 0.1, ['spike', 'drift'], np.random.default_rng(123))
        assert np.array_equal(r1, r2)
        assert np.array_equal(l1, l2)
        assert np.array_equal(tl1, tl2)

    def test_type_mapping_consistency(self):
        """If labels[i] == 0 then type_labels[i] == 0 (no anomaly => type 0)."""
        data = np.ones((250, 5), dtype=np.float64) * 3.0
        rng = np.random.default_rng(200)
        _, labels, type_labels = inject_anomalies(data, 0.2, ['spike', 'correlated', 'drift'], rng)
        mask_normal = labels == 0
        assert np.all(type_labels[mask_normal] == 0)

    def test_generate_dataset_uses_consistent_type_mapping(self):
        """If labels[i] == 0 then type_labels[i] == 0."""
        _, labels, type_labels = generate_dataset(4, 300, 0.15, ['spike', 'correlated', 'drift'], seed=42)
        mask_normal = labels == 0
        assert np.all(type_labels[mask_normal] == 0)

    def test_spike_type_code_is_one(self):
        """When only spike anomalies are used, nonzero type_labels are all 1."""
        data = np.ones((300, 3), dtype=np.float64)
        rng = np.random.default_rng(300)
        _, _, type_labels = inject_anomalies(data, 0.2, ['spike'], rng)
        nonzero = type_labels[type_labels != 0]
        if len(nonzero) > 0:
            assert np.all(nonzero == 1)

    def test_correlated_type_code_is_two(self):
        """When only correlated anomalies are used, nonzero type_labels are all 2."""
        data = np.ones((300, 4), dtype=np.float64)
        rng = np.random.default_rng(301)
        _, _, type_labels = inject_anomalies(data, 0.2, ['correlated'], rng)
        nonzero = type_labels[type_labels != 0]
        if len(nonzero) > 0:
            assert np.all(nonzero == 2)

    def test_drift_type_code_is_three(self):
        """When only drift anomalies are used, nonzero type_labels are all 3."""
        data = np.ones((300, 3), dtype=np.float64)
        rng = np.random.default_rng(302)
        _, _, type_labels = inject_anomalies(data, 0.2, ['drift'], rng)
        nonzero = type_labels[type_labels != 0]
        if len(nonzero) > 0:
            assert np.all(nonzero == 3)

    def test_generate_dataset_spike_only_type_labels(self):
        """generate_dataset with only spike type produces only 0 and 1 in type_labels."""
        _, _, type_labels = generate_dataset(3, 300, 0.2, ['spike'], seed=50)
        unique = set(np.unique(type_labels).tolist())
        assert unique.issubset({0, 1})
