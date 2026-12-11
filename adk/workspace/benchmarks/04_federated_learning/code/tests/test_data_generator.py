"""Unit tests for data_generator module."""
import numpy as np
import pytest

from parameters import (
    N_SAMPLES,
    N_FEATURES,
    N_CLASSES,
    CLASS_WEIGHTS,
    TEST_FRACTION,
    N_CLIENTS,
)
from data_generator import generate_data, dirichlet_partition, get_federated_dataset


class TestGenerateData:
    def test_returns_tuple_of_two_arrays(self):
        result = generate_data(100, 5, len(CLASS_WEIGHTS), seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 2
        assert isinstance(result[0], np.ndarray)
        assert isinstance(result[1], np.ndarray)

    def test_X_shape(self):
        n, f = 200, 7
        X, y = generate_data(n, f, len(CLASS_WEIGHTS), seed=0)
        assert X.shape == (n, f)

    def test_y_shape(self):
        n, f = 150, 3
        X, y = generate_data(n, f, len(CLASS_WEIGHTS), seed=1)
        assert y.shape == (n,)

    def test_labels_in_valid_range(self):
        _, y = generate_data(300, 4, len(CLASS_WEIGHTS), seed=2)
        assert set(np.unique(y)).issubset(set(range(len(CLASS_WEIGHTS))))

    def test_determinism(self):
        X1, y1 = generate_data(80, 3, len(CLASS_WEIGHTS), seed=99)
        X2, y2 = generate_data(80, 3, len(CLASS_WEIGHTS), seed=99)
        assert np.array_equal(X1, X2)
        assert np.array_equal(y1, y2)

    def test_different_seed_different_data(self):
        X1, y1 = generate_data(100, 3, len(CLASS_WEIGHTS), seed=10)
        X2, y2 = generate_data(100, 3, len(CLASS_WEIGHTS), seed=20)
        assert not np.array_equal(X1, X2)
        assert not np.array_equal(y1, y2)

    def test_labels_not_all_same(self):
        _, y = generate_data(500, 3, len(CLASS_WEIGHTS), seed=7)
        n_unique = len(np.unique(y))
        assert n_unique > 1, "All labels are the same"

    def test_X_is_standard_normal_like(self):
        X, _ = generate_data(5000, 3, len(CLASS_WEIGHTS), seed=5)
        assert abs(np.mean(X)) < 0.1
        assert abs(np.std(X) - 1.0) < 0.15

    def test_class_distribution_matches_weights(self):
        _, y = generate_data(3000, 2, len(CLASS_WEIGHTS), seed=42)
        counts = [np.sum(y == k) for k in range(len(CLASS_WEIGHTS))]
        counts_arr = np.array(counts, dtype=float)
        assert int(np.argmax(counts_arr)) == int(np.argmax(np.array(CLASS_WEIGHTS)))


class TestDirichletPartition:
    def _make_simple_data(self, n=200, n_classes=3):
        indices = np.arange(n)
        rng = np.random.default_rng(0)
        labels = rng.integers(0, n_classes, size=n)
        return indices, labels

    def test_returns_list_of_correct_length(self):
        indices, labels = self._make_simple_data()
        n_clients = 5
        result = dirichlet_partition(indices, labels, n_clients, alpha=0.5, seed=1)
        assert isinstance(result, list)
        assert len(result) == n_clients

    def test_each_element_is_numpy_array(self):
        indices, labels = self._make_simple_data()
        result = dirichlet_partition(indices, labels, 4, alpha=0.5, seed=2)
        for part in result:
            assert isinstance(part, np.ndarray)

    def test_indices_partition_is_complete(self):
        indices, labels = self._make_simple_data(n=100)
        n_clients = 5
        result = dirichlet_partition(indices, labels, n_clients, alpha=0.5, seed=3)
        all_assigned = np.sort(np.concatenate(result))
        assert np.array_equal(all_assigned, np.sort(indices))

    def test_determinism(self):
        indices, labels = self._make_simple_data()
        r1 = dirichlet_partition(indices, labels, 4, alpha=0.3, seed=10)
        r2 = dirichlet_partition(indices, labels, 4, alpha=0.3, seed=10)
        for p1, p2 in zip(r1, r2):
            assert np.array_equal(p1, p2)

    def test_different_seed_different_partition(self):
        indices, labels = self._make_simple_data()
        r1 = dirichlet_partition(indices, labels, 4, alpha=0.5, seed=10)
        r2 = dirichlet_partition(indices, labels, 4, alpha=0.5, seed=20)
        any_diff = any(not np.array_equal(p1, p2) for p1, p2 in zip(r1, r2))
        assert any_diff

    def test_low_alpha_more_heterogeneous(self):
        indices, labels = self._make_simple_data(n=500, n_classes=5)
        n_clients = 5
        result_low = dirichlet_partition(indices, labels, n_clients, alpha=0.1, seed=42)
        result_high = dirichlet_partition(indices, labels, n_clients, alpha=100.0, seed=42)
        sizes_low = np.array([len(p) for p in result_low], dtype=float)
        sizes_high = np.array([len(p) for p in result_high], dtype=float)
        cv_low = np.std(sizes_low) / np.mean(sizes_low)
        cv_high = np.std(sizes_high) / np.mean(sizes_high)
        assert cv_low > cv_high, (
            f"Low alpha (cv={cv_low:.3f}) should be more heterogeneous "
            f"than high alpha (cv={cv_high:.3f})"
        )


class TestGetFederatedDataset:
    def test_returns_tuple_of_five_elements(self):
        result = get_federated_dataset(alpha=0.5, seed=0)
        assert isinstance(result, tuple)
        assert len(result) == 5

    def test_shapes_of_X_train_and_X_test(self):
        X_train, y_train, X_test, y_test, _ = get_federated_dataset(alpha=0.5, seed=1)
        n_total = N_SAMPLES
        n_test_expected = int(n_total * TEST_FRACTION)
        n_train_expected = n_total - n_test_expected
        assert X_train.shape == (n_train_expected, N_FEATURES)
        assert X_test.shape == (n_test_expected, N_FEATURES)

    def test_shapes_of_y_train_and_y_test(self):
        _, y_train, _, y_test, _ = get_federated_dataset(alpha=0.5, seed=2)
        n_total = N_SAMPLES
        n_test_expected = int(n_total * TEST_FRACTION)
        n_train_expected = n_total - n_test_expected
        assert y_train.shape == (n_train_expected,)
        assert y_test.shape == (n_test_expected,)

    def test_client_partitions_length(self):
        *_, client_partitions = get_federated_dataset(alpha=0.5, seed=3)
        assert isinstance(client_partitions, list)
        assert len(client_partitions) == N_CLIENTS

    def test_client_partitions_cover_training_indices(self):
        X_train, y_train, X_test, y_test, client_partitions = get_federated_dataset(
            alpha=0.5, seed=4
        )
        all_indices = np.sort(np.concatenate(client_partitions))
        expected = np.arange(len(X_train))
        assert np.array_equal(all_indices, expected)

    def test_determinism(self):
        r1 = get_federated_dataset(alpha=0.5, seed=55)
        r2 = get_federated_dataset(alpha=0.5, seed=55)
        assert np.array_equal(r1[0], r2[0])
        assert np.array_equal(r1[1], r2[1])
        assert np.array_equal(r1[2], r2[2])
        assert np.array_equal(r1[3], r2[3])
        for p1, p2 in zip(r1[4], r2[4]):
            assert np.array_equal(p1, p2)

    def test_different_seed_different_data(self):
        r1 = get_federated_dataset(alpha=0.5, seed=10)
        r2 = get_federated_dataset(alpha=0.5, seed=99)
        assert not np.array_equal(r1[0], r2[0])

    def test_labels_in_valid_range(self):
        _, y_train, _, y_test, _ = get_federated_dataset(alpha=0.5, seed=7)
        valid = set(range(N_CLASSES))
        assert set(np.unique(y_train)).issubset(valid)
        assert set(np.unique(y_test)).issubset(valid)

    def test_nonempty_partitions(self):
        *_, client_partitions = get_federated_dataset(alpha=1.0, seed=8)
        nonempty = sum(1 for p in client_partitions if len(p) > 0)
        assert nonempty >= N_CLIENTS // 2
