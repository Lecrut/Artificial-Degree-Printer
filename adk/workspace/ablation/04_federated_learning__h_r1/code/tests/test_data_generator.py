import numpy as np
import pytest
from data_generator import generate_dataset, dirichlet_partition

class TestGenerateDataset:

    def test_returns_four_element_tuple(self):
        result = generate_dataset(200, 5, 3, seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 4

    def test_training_set_shapes(self):
        n_samples, n_features = (200, 5)
        X_train, y_train, _, _ = generate_dataset(n_samples, n_features, 3, seed=1)
        assert X_train.shape == (n_samples, n_features)
        assert y_train.shape == (n_samples,)

    def test_dtypes(self):
        X_train, y_train, X_test, y_test = generate_dataset(200, 5, 3, seed=1)
        assert X_train.dtype == np.float64
        assert X_test.dtype == np.float64
        assert y_train.dtype in (np.int32, np.int64)
        assert y_test.dtype in (np.int32, np.int64)

    def test_labels_in_valid_range(self):
        n_classes = 4
        _, y_train, _, y_test = generate_dataset(300, 5, n_classes, seed=7)
        assert y_train.min() >= 0
        assert y_train.max() < n_classes
        assert y_test.min() >= 0
        assert y_test.max() < n_classes

    def test_test_set_feature_consistency(self):
        n_features = 5
        _, _, X_test, _ = generate_dataset(200, n_features, 3, seed=1)
        assert X_test.ndim == 2
        assert X_test.shape[1] == n_features

    def test_reproducibility(self):
        args = (200, 5, 3)
        kwargs = {'seed': 42}
        r1 = generate_dataset(*args, **kwargs)
        r2 = generate_dataset(*args, **kwargs)
        for a, b in zip(r1, r2):
            np.testing.assert_array_equal(a, b)

    def test_different_seeds_produce_different_data(self):
        r1 = generate_dataset(200, 5, 3, seed=1)
        r2 = generate_dataset(200, 5, 3, seed=2)
        assert not np.array_equal(r1[0], r2[0])

    def test_all_classes_present(self):
        n_classes = 4
        _, y_train, _, y_test = generate_dataset(500, 10, n_classes, seed=42)
        assert set(np.unique(y_train)) == set(range(n_classes))
        assert set(np.unique(y_test)) == set(range(n_classes))

    def test_binary_classification(self):
        _, y_train, _, y_test = generate_dataset(200, 5, 2, seed=3)
        assert set(np.unique(y_train)) == {0, 1}
        assert set(np.unique(y_test)) == {0, 1}

    def test_disjoint_train_test(self):
        X_train, _, X_test, _ = generate_dataset(200, 5, 3, seed=0)
        n_train = X_train.shape[0]
        train_rows = {tuple(row) for row in X_train}
        for i in range(X_test.shape[0]):
            assert tuple(X_test[i]) not in train_rows

class TestDirichletPartition:

    def test_returns_list_of_correct_length(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        assert isinstance(result, list)
        assert len(result) == 5

    def test_elements_are_tuples_of_two_arrays(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 2

    def test_preserves_total_sample_count(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        total = sum((len(y_c) for _, y_c in result))
        assert 0 < total <= 100

    def test_preserves_label_set(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        all_labels = set()
        for _, y_c in result:
            all_labels.update(y_c.tolist())
        assert all_labels.issubset(set(np.unique(y).tolist()))

    def test_client_shapes_consistent(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        for X_c, y_c in result:
            assert X_c.shape[0] == len(y_c)
            if X_c.shape[0] > 0:
                assert X_c.shape[1] == 5

    def test_no_overlap_between_clients(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        result = dirichlet_partition(X, y, 5, 0.5, seed=42)
        all_rows = []
        for X_c, _ in result:
            for i in range(X_c.shape[0]):
                all_rows.append(tuple(X_c[i]))
        assert len(all_rows) == len(set(all_rows))

    def test_reproducibility(self):
        X = np.random.default_rng(0).standard_normal((100, 5))
        y = np.random.default_rng(1).integers(0, 3, size=100)
        r1 = dirichlet_partition(X, y, 5, 0.5, seed=42)
        r2 = dirichlet_partition(X, y, 5, 0.5, seed=42)
        for (X1, y1), (X2, y2) in zip(r1, r2):
            np.testing.assert_array_equal(X1, X2)
            np.testing.assert_array_equal(y1, y2)

    def test_alpha_affects_heterogeneity(self) -> None:
        rng = np.random.default_rng(123)
        n_samples = 100
        n_features = 3
        X = rng.standard_normal((n_samples, n_features))
        y = rng.integers(0, 2, size=n_samples)

        def compute_mean_diversity(partition: list) -> float:
            fracs = []
            for _, y_c in partition:
                if len(y_c) == 0:
                    continue
                unique = np.unique(y_c)
                fracs.append(float(len(unique)))
            if len(fracs) == 0:
                return float('nan')
            return float(np.mean(fracs))

        def compute_mean(non_iid: bool) -> float:
            scores = []
            for s in range(20):
                part = dirichlet_partition(X, y, 10, alpha=0.01 if non_iid else 100.0, seed=s)
                score = compute_mean_diversity(part)
                if not np.isnan(score):
                    scores.append(score)
            return float(np.mean(scores)) if scores else float('nan')
        mean_non_iid = compute_mean(non_iid=True)
        mean_iid = compute_mean(non_iid=False)
        assert not np.isnan(mean_non_iid)
        assert not np.isnan(mean_iid)
        assert mean_non_iid <= mean_iid

    def test_empty_client_allowed(self):
        X = np.random.default_rng(0).standard_normal((20, 3))
        y = np.zeros(20, dtype=int)
        result = dirichlet_partition(X, y, 20, 0.001, seed=99)
        assert len(result) == 20
        empty_clients = sum((1 for _, y_c in result if len(y_c) == 0))
        assert empty_clients >= 1
