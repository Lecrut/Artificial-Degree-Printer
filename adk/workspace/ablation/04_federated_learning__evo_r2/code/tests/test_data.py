import numpy as np
import pytest
from academic_blueprint.data import generate_dataset, partition_dirichlet, get_client_data, get_global_test_set
from academic_blueprint.parameters import VAL_FRACTION

class TestGenerateDataset:

    def test_returns_dict_with_correct_keys(self):
        ds = generate_dataset(100, 10, 3, seed=42)
        assert isinstance(ds, dict)
        assert 'X' in ds
        assert 'y' in ds

    def test_shapes_and_dtypes(self):
        n_samples, n_features, n_classes = (200, 10, 3)
        ds = generate_dataset(n_samples, n_features, n_classes, seed=0)
        assert ds['X'].shape == (n_samples, n_features)
        assert ds['X'].dtype == np.float64
        assert ds['y'].shape == (n_samples,)
        assert np.issubdtype(ds['y'].dtype, np.integer)

    def test_labels_in_valid_range(self):
        n_classes = 3
        ds = generate_dataset(150, 10, n_classes, seed=1)
        assert ds['y'].min() >= 0
        assert ds['y'].max() < n_classes

    def test_determinism_same_seed(self):
        ds1 = generate_dataset(100, 10, 3, seed=99)
        ds2 = generate_dataset(100, 10, 3, seed=99)
        assert np.array_equal(ds1['X'], ds2['X'])
        assert np.array_equal(ds1['y'], ds2['y'])

    def test_different_seeds_produce_different_data(self):
        ds1 = generate_dataset(100, 10, 3, seed=1)
        ds2 = generate_dataset(100, 10, 3, seed=2)
        assert not np.array_equal(ds1['X'], ds2['X'])

    def test_raises_value_error_when_samples_lt_classes(self):
        with pytest.raises(ValueError):
            generate_dataset(2, 10, 10, seed=0)

class TestPartitionDirichlet:

    def test_returns_list_of_n_clients_dicts(self):
        ds = generate_dataset(300, 10, 3, seed=42)
        n_clients = 5
        partition = partition_dirichlet(ds, n_clients, alpha=0.5, seed=42)
        assert isinstance(partition, list)
        assert len(partition) == n_clients
        for client_dict in partition:
            assert isinstance(client_dict, dict)
            assert set(client_dict.keys()) == {'X_train', 'y_train', 'X_val', 'y_val', 'X_test', 'y_test'}

    def test_split_fractions_sum_to_client_total(self):
        ds = generate_dataset(500, 10, 3, seed=7)
        n_clients = 4
        partition = partition_dirichlet(ds, n_clients, alpha=1.0, seed=7)
        total_across_clients = 0
        for cd in partition:
            n_train = cd['X_train'].shape[0]
            n_val = cd['X_val'].shape[0]
            n_test = cd['X_test'].shape[0]
            total_across_clients += n_train + n_val + n_test
            total = n_train + n_val + n_test
            if total > 0:
                assert abs(n_val / total - VAL_FRACTION) < 0.15
                assert abs(n_test / total - VAL_FRACTION) < 0.15
        assert total_across_clients == 500

    def test_dtypes_and_shapes(self):
        ds = generate_dataset(200, 10, 3, seed=5)
        partition = partition_dirichlet(ds, 3, alpha=1.0, seed=5)
        for cd in partition:
            for prefix in ('X_train', 'X_val', 'X_test'):
                X = cd[prefix]
                y = cd[prefix.replace('X_', 'y_')]
                n_i = X.shape[0]
                assert X.shape[1] == 10
                assert y.shape[0] == n_i
                assert X.dtype == np.float64
                assert np.issubdtype(y.dtype, np.integer)

    def test_determinism(self):
        ds = generate_dataset(300, 10, 3, seed=10)
        p1 = partition_dirichlet(ds, 5, alpha=0.5, seed=42)
        p2 = partition_dirichlet(ds, 5, alpha=0.5, seed=42)
        for c1, c2 in zip(p1, p2):
            assert np.array_equal(c1['X_train'], c2['X_train'])
            assert np.array_equal(c1['y_train'], c2['y_train'])

    def test_low_alpha_some_clients_may_be_empty(self):
        """With low alpha, at least one client should have zero training samples."""
        ds = generate_dataset(200, 10, 3, seed=3)
        partition = partition_dirichlet(ds, 10, alpha=0.01, seed=3)
        empty_clients = sum((1 for cd in partition if cd['X_train'].shape[0] == 0))
        assert empty_clients >= 1

    def test_raises_value_error_for_nonpositive_clients(self):
        ds = generate_dataset(100, 10, 3, seed=0)
        with pytest.raises(ValueError):
            partition_dirichlet(ds, 0, alpha=1.0, seed=0)
        with pytest.raises(ValueError):
            partition_dirichlet(ds, -3, alpha=1.0, seed=0)

    def test_non_iid_partition_has_class_imbalance(self):
        """With low alpha, clients should not all have uniform class distributions."""
        ds = generate_dataset(600, 10, 3, seed=8)
        partition = partition_dirichlet(ds, 5, alpha=0.1, seed=8)
        found_skew = False
        for cd in partition:
            y = cd['y_train']
            if y.shape[0] < 10:
                continue
            counts = np.bincount(y, minlength=3).astype(float)
            props = counts / counts.sum()
            if np.any(props > 0.8) or np.any(props < 0.05):
                found_skew = True
                break
        assert found_skew, 'Expected at least one client with skewed class distribution at low alpha'

class TestGetClientData:

    def test_returns_six_tuple_with_correct_shapes(self):
        ds = generate_dataset(300, 10, 3, seed=42)
        partition = partition_dirichlet(ds, 3, alpha=1.0, seed=42)
        result = get_client_data(partition, 0)
        assert isinstance(result, tuple)
        assert len(result) == 6
        X_train, y_train, X_val, y_val, X_test, y_test = result
        assert X_train.shape[1] == 10
        assert y_train.shape[0] == X_train.shape[0]
        assert X_val.shape[1] == 10
        assert y_val.shape[0] == X_val.shape[0]
        assert X_test.shape[1] == 10
        assert y_test.shape[0] == X_test.shape[0]

    def test_matches_partition_entry(self):
        ds = generate_dataset(300, 10, 3, seed=11)
        partition = partition_dirichlet(ds, 4, alpha=1.0, seed=11)
        client_id = 2
        X_train, y_train, X_val, y_val, X_test, y_test = get_client_data(partition, client_id)
        cd = partition[client_id]
        assert np.array_equal(X_train, cd['X_train'])
        assert np.array_equal(y_train, cd['y_train'])
        assert np.array_equal(X_val, cd['X_val'])
        assert np.array_equal(y_val, cd['y_val'])
        assert np.array_equal(X_test, cd['X_test'])
        assert np.array_equal(y_test, cd['y_test'])

    def test_negative_indexing(self):
        ds = generate_dataset(200, 10, 3, seed=0)
        partition = partition_dirichlet(ds, 3, alpha=1.0, seed=0)
        result_pos = get_client_data(partition, 0)
        result_neg = get_client_data(partition, -3)
        assert np.array_equal(result_pos[0], result_neg[0])

    def test_index_out_of_range_raises(self):
        ds = generate_dataset(200, 10, 3, seed=0)
        partition = partition_dirichlet(ds, 3, alpha=1.0, seed=0)
        with pytest.raises(IndexError):
            get_client_data(partition, 3)
        with pytest.raises(IndexError):
            get_client_data(partition, -4)

    def test_non_empty_client_returns_non_empty_arrays(self):
        """Ensure a client with data returns actual data, not empty arrays."""
        ds = generate_dataset(600, 10, 3, seed=42)
        partition = partition_dirichlet(ds, 3, alpha=1.0, seed=42)
        found_nonempty = False
        for cid in range(len(partition)):
            X_train, y_train, _, _, _, _ = get_client_data(partition, cid)
            if X_train.shape[0] > 0:
                found_nonempty = True
                break
        assert found_nonempty, 'At least one client should have non-empty training data'

class TestGetGlobalTestSet:

    def test_returns_two_tuple(self):
        ds = generate_dataset(200, 10, 3, seed=42)
        partition = partition_dirichlet(ds, 4, alpha=1.0, seed=42)
        result = get_global_test_set(partition)
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_shapes_and_dtypes(self):
        n_features = 10
        ds = generate_dataset(300, n_features, 3, seed=42)
        n_clients = 4
        partition = partition_dirichlet(ds, n_clients, alpha=1.0, seed=42)
        X_global, y_global = get_global_test_set(partition)
        assert X_global.ndim == 2
        assert X_global.shape[1] == n_features
        assert y_global.ndim == 1
        assert X_global.shape[0] == y_global.shape[0]
        assert X_global.dtype == np.float64
        assert np.issubdtype(y_global.dtype, np.integer)

    def test_total_test_count_matches_sum(self):
        ds = generate_dataset(400, 10, 3, seed=9)
        n_clients = 5
        partition = partition_dirichlet(ds, n_clients, alpha=0.5, seed=9)
        X_global, y_global = get_global_test_set(partition)
        expected_total = sum((cd['X_test'].shape[0] for cd in partition))
        assert X_global.shape[0] == expected_total
        assert y_global.shape[0] == expected_total

    def test_global_test_set_is_nonempty(self):
        ds = generate_dataset(500, 10, 3, seed=42)
        partition = partition_dirichlet(ds, 5, alpha=1.0, seed=42)
        X_global, y_global = get_global_test_set(partition)
        assert X_global.shape[0] > 0
        assert y_global.shape[0] > 0

    def test_ordering_by_client_id(self):
        """Global test set rows should be ordered by client id."""
        ds = generate_dataset(400, 10, 3, seed=42)
        n_clients = 4
        partition = partition_dirichlet(ds, n_clients, alpha=1.0, seed=42)
        X_global, y_global = get_global_test_set(partition)
        expected_X_parts = []
        expected_y_parts = []
        for cd in partition:
            expected_X_parts.append(cd['X_test'])
            expected_y_parts.append(cd['y_test'])
        expected_X = np.concatenate(expected_X_parts, axis=0)
        expected_y = np.concatenate(expected_y_parts, axis=0)
        assert np.array_equal(X_global, expected_X)
        assert np.array_equal(y_global, expected_y)

    def test_all_empty_test_sets(self):
        """If all clients have empty test sets, return empty arrays."""
        empty_partition = [{'X_train': np.empty((0, 4)), 'y_train': np.empty((0,), dtype=int), 'X_val': np.empty((0, 4)), 'y_val': np.empty((0,), dtype=int), 'X_test': np.empty((0, 4)), 'y_test': np.empty((0,), dtype=int)} for _ in range(3)]
        X_global, y_global = get_global_test_set(empty_partition)
        assert X_global.shape == (0, 4)
        assert y_global.shape == (0,)

    def test_determinism(self):
        ds = generate_dataset(300, 10, 3, seed=42)
        p1 = partition_dirichlet(ds, 4, alpha=1.0, seed=42)
        p2 = partition_dirichlet(ds, 4, alpha=1.0, seed=42)
        X1, y1 = get_global_test_set(p1)
        X2, y2 = get_global_test_set(p2)
        assert np.array_equal(X1, X2)
        assert np.array_equal(y1, y2)
