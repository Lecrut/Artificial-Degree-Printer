import numpy as np
import pytest
from data_generator import generate_dataset, partition_dirichlet

class TestGenerateDataset:
    """Tests for the generate_dataset function."""

    def test_returns_four_arrays(self):
        """generate_dataset returns a tuple of exactly 4 arrays."""
        result = generate_dataset(n_samples=100, n_features=3, n_classes=4, seed=42)
        assert isinstance(result, tuple)
        assert len(result) == 4

    def test_X_shapes_and_dtypes(self):
        """X_train and X_test have shape (n, n_features) and dtype float64."""
        n_samples, n_features, n_classes = (200, 5, 3)
        X_train, X_test, y_train, y_test = generate_dataset(n_samples=n_samples, n_features=n_features, n_classes=n_classes, seed=0)
        assert X_train.ndim == 2
        assert X_train.shape[1] == n_features
        assert X_train.dtype == np.float64
        assert X_test.ndim == 2
        assert X_test.shape[1] == n_features
        assert X_test.dtype == np.float64

    def test_y_shapes_and_dtypes(self):
        """y arrays have shape (n,) and dtype int64."""
        n_samples, n_features, n_classes = (100, 3, 5)
        X_train, X_test, y_train, y_test = generate_dataset(n_samples=n_samples, n_features=n_features, n_classes=n_classes, seed=1)
        assert y_train.ndim == 1
        assert y_test.ndim == 1
        assert y_train.dtype == np.int64
        assert y_test.dtype == np.int64

    def test_train_test_sizes_sum_to_n_samples(self):
        """Training and test set sizes sum to n_samples."""
        n_samples, n_features, n_classes = (150, 4, 3)
        X_train, X_test, y_train, y_test = generate_dataset(n_samples=n_samples, n_features=n_features, n_classes=n_classes, seed=7)
        assert len(X_train) + len(X_test) == n_samples
        assert len(y_train) + len(y_test) == n_samples

    def test_balanced_classes(self):
        """Labels are assigned cyclically so each class has equal count."""
        n_samples, n_features, n_classes = (120, 3, 4)
        X_train, X_test, y_train, y_test = generate_dataset(n_samples=n_samples, n_features=n_features, n_classes=n_classes, seed=5)
        y_full = np.concatenate([y_train, y_test])
        for c in range(n_classes):
            count = np.sum(y_full == c)
            assert count == n_samples // n_classes

    def test_labels_in_valid_range(self):
        """All labels are in [0, n_classes - 1]."""
        n_samples, n_features, n_classes = (80, 3, 6)
        X_train, X_test, y_train, y_test = generate_dataset(n_samples=n_samples, n_features=n_features, n_classes=n_classes, seed=3)
        y_full = np.concatenate([y_train, y_test])
        assert y_full.min() >= 0
        assert y_full.max() < n_classes

    def test_determinism_same_seed(self):
        """Two calls with the same seed produce identical arrays."""
        args = dict(n_samples=100, n_features=4, n_classes=3, seed=99)
        r1 = generate_dataset(**args)
        r2 = generate_dataset(**args)
        for a1, a2 in zip(r1, r2):
            assert np.array_equal(a1, a2)

    def test_different_seeds_differ(self):
        """Two calls with different seeds produce different X arrays."""
        r1 = generate_dataset(n_samples=100, n_features=4, n_classes=3, seed=1)
        r2 = generate_dataset(n_samples=100, n_features=4, n_classes=3, seed=2)
        assert not np.array_equal(r1[0], r2[0])

    def test_nonzero_variance(self):
        """X_train has non-zero variance (data is not all zeros)."""
        X_train, _, _, _ = generate_dataset(n_samples=100, n_features=5, n_classes=3, seed=10)
        assert np.std(X_train) > 0

class TestPartitionDirichlet:
    """Tests for the partition_dirichlet function."""

    @pytest.fixture
    def sample_data(self):
        """Generate a small dataset for partition tests."""
        return generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)

    def test_returns_list_of_length_n_clients(self, sample_data):
        """Returns a list with exactly n_clients elements."""
        X_train, _, y_train, _ = sample_data
        n_clients = 5
        result = partition_dirichlet(X_train, y_train, n_clients=n_clients, alpha=0.5, seed=0)
        assert isinstance(result, list)
        assert len(result) == n_clients

    def test_elements_are_tuples_of_two_arrays(self, sample_data):
        """Each element is a tuple (X_i, y_i)."""
        X_train, _, y_train, _ = sample_data
        result = partition_dirichlet(X_train, y_train, n_clients=3, alpha=0.5, seed=1)
        for item in result:
            assert isinstance(item, tuple)
            assert len(item) == 2

    def test_client_arrays_shapes_and_dtypes(self):
        """X_i has shape (n_i, n_features) and y_i has shape (n_i,).

        Per the interface, y_i is a 1-D int64 label vector.
        """
        X, y = (generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[0], generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[2])
        n_features = X.shape[1]
        result = partition_dirichlet(X, y, n_clients=4, alpha=0.5, seed=2)
        for X_i, y_i in result:
            assert X_i.ndim == 2
            assert X_i.shape[1] == n_features
            assert y_i.ndim == 1
            assert y_i.shape == (X_i.shape[0],)
            assert len(X_i) == len(y_i)
            assert y_i.dtype == np.int64

    def test_preserves_total_samples(self):
        """Total samples across all clients equals len(X).

        partition_dirichlet assigns every sample exactly once, so the
        total must equal the original dataset size.
        """
        X, y = (generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[0], generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[2])
        n_total = X.shape[0]
        result = partition_dirichlet(X, y, n_clients=5, alpha=0.5, seed=3)
        total = sum((X_i.shape[0] for X_i, _ in result))
        assert total == n_total

    def test_preserves_class_distribution(self):
        """All classes are represented across clients and only valid
        class labels appear.

        y is 1-D int64 with labels in [0, n_classes-1]. Each client's
        y_i must contain only labels in that range, and every class
        must appear somewhere across clients.
        """
        n_classes = 3
        X, y = (generate_dataset(n_samples=100, n_features=3, n_classes=n_classes, seed=42)[0], generate_dataset(n_samples=100, n_features=3, n_classes=n_classes, seed=42)[2])
        result = partition_dirichlet(X, y, n_clients=5, alpha=0.5, seed=4)
        all_classes_seen = set()
        for _, y_i in result:
            if y_i.shape[0] > 0:
                classes_present = set(np.unique(y_i).tolist())
                assert classes_present.issubset(set(range(n_classes))), f'Invalid labels: {classes_present - set(range(n_classes))}'
                all_classes_seen.update(classes_present)
        assert all_classes_seen == set(range(n_classes))

    def test_determinism_same_seed(self, sample_data):
        """Two calls with the same seed produce identical partitions."""
        X_train, _, y_train, _ = sample_data
        r1 = partition_dirichlet(X_train, y_train, n_clients=4, alpha=0.5, seed=77)
        r2 = partition_dirichlet(X_train, y_train, n_clients=4, alpha=0.5, seed=77)
        for (X1, y1), (X2, y2) in zip(r1, r2):
            assert np.array_equal(X1, X2)
            assert np.array_equal(y1, y2)

    def test_different_seeds_differ(self, sample_data):
        """Different seeds produce different partitions."""
        X_train, _, y_train, _ = sample_data
        r1 = partition_dirichlet(X_train, y_train, n_clients=4, alpha=0.5, seed=1)
        r2 = partition_dirichlet(X_train, y_train, n_clients=4, alpha=0.5, seed=2)
        any_diff = any((not np.array_equal(X1, X2) for (X1, _), (X2, _) in zip(r1, r2)))
        assert any_diff

    def test_low_alpha_produces_skew(self):
        """Low alpha produces highly non-uniform partitions (non-IID).

        With a very low alpha (e.g. 0.01), each Dirichlet draw for a
        given class concentrates its mass on one or very few clients,
        causing high variance in client sample counts compared to a
        near-uniform split at high alpha.
        """
        X, y = (generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[0], generate_dataset(n_samples=100, n_features=3, n_classes=3, seed=42)[2])
        n_clients = 5
        result_low = partition_dirichlet(X, y, n_clients=n_clients, alpha=0.01, seed=10)
        counts_low = np.array([X_i.shape[0] for X_i, _ in result_low], dtype=np.float64)
        std_low = np.std(counts_low)
        result_high = partition_dirichlet(X, y, n_clients=n_clients, alpha=10.0, seed=10)
        counts_high = np.array([X_i.shape[0] for X_i, _ in result_high], dtype=np.float64)
        std_high = np.std(counts_high)
        assert std_low > std_high

    def test_empty_client_has_correct_dtypes(self, sample_data):
        """A client with zero samples has empty arrays with correct dtypes."""
        X_train, _, y_train, _ = sample_data
        result = partition_dirichlet(X_train, y_train, n_clients=50, alpha=0.01, seed=42)
        for X_i, y_i in result:
            assert X_i.shape[1] == X_train.shape[1]
            assert X_i.dtype == np.float64
            assert y_i.dtype == np.int64
            if len(X_i) == 0:
                assert X_i.shape[0] == 0
                assert y_i.shape[0] == 0
