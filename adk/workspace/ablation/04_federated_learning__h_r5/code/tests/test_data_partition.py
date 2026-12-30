import numpy as np
import pytest
from data_partition import generate_synthetic_data, dirichlet_partition, create_global_test_set


def test_generate_synthetic_data_shapes_and_dtypes():
    """Check output shapes and dtypes match the declared interface."""
    n_classes, n_features, n_samples = (4, 5, 20)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=42)
    assert X.shape == (n_classes * n_samples, n_features)
    assert y.shape == (n_classes * n_samples,)
    assert X.dtype == np.float64
    assert y.dtype == np.int64


def test_generate_synthetic_data_labels_range():
    """Labels must be in [0, n_classes-1] and all classes present."""
    n_classes, n_features, n_samples = (3, 4, 15)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=0)
    unique_labels = set(np.unique(y))
    assert unique_labels == set(range(n_classes))


def test_generate_synthetic_data_ordered_by_class():
    """Rows must be ordered by class: all class 0 first, then 1, etc."""
    n_classes, n_features, n_samples = (5, 3, 10)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=1)
    for c in range(n_classes):
        chunk = y[c * n_samples:(c + 1) * n_samples]
        assert np.all(chunk == c), f'Chunk for class {c} has wrong labels'


def test_generate_synthetic_data_determinism():
    """Two calls with same args and seed must produce identical arrays."""
    args = (3, 4, 12, 7)
    X1, y1 = generate_synthetic_data(*args)
    X2, y2 = generate_synthetic_data(*args)
    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)


def test_generate_synthetic_data_different_seeds_differ():
    """Different seeds must produce different data."""
    X1, y1 = generate_synthetic_data(3, 4, 10, seed=1)
    X2, y2 = generate_synthetic_data(3, 4, 10, seed=2)
    assert not np.array_equal(X1, X2)


def test_generate_synthetic_data_class_means_separated():
    """Class centroids must lie on a sphere of radius 3 and be well-separated."""
    n_classes, n_features, n_samples = (3, 4, 100)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=99)
    centroids = []
    for c in range(n_classes):
        mask = y == c
        centroids.append(X[mask].mean(axis=0))
    centroids = np.array(centroids)
    norms = np.linalg.norm(centroids, axis=1)
    for norm in norms:
        assert 2.5 < norm < 3.5, f'Centroid norm {norm} not within 0.5 of expected radius 3.0'
    for i in range(n_classes):
        for j in range(i + 1, n_classes):
            dist = np.linalg.norm(centroids[i] - centroids[j])
            assert dist > 1.0, f'Centroids ({i},{j}) are too close: {dist}'


def test_dirichlet_partition_single_client():
    """With n_clients=1, single element contains the full dataset."""
    n_classes, n_features, n_samples = (3, 4, 20)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=10)
    partitions = dirichlet_partition(X, y, n_clients=1, alpha=0.5, seed=10)
    assert len(partitions) == 1
    X_c, y_c = partitions[0]
    assert X_c.shape[0] == len(X)
    assert y_c.shape[0] == len(y)
    assert np.array_equal(np.sort(y_c), np.sort(y))


def test_dirichlet_partition_returns_n_clients():
    """Must return a list of length n_clients."""
    n_classes, n_features, n_samples = (4, 3, 30)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=5)
    n_clients = 5
    partitions = dirichlet_partition(X, y, n_clients=n_clients, alpha=1.0, seed=5)
    assert isinstance(partitions, list)
    assert len(partitions) == n_clients


def test_dirichlet_partition_shapes_and_dtypes():
    """Each partition element must be (X_client, y_client) with correct dtypes."""
    n_classes, n_features, n_samples = (3, 5, 25)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=42)
    partitions = dirichlet_partition(X, y, n_clients=4, alpha=0.5, seed=42)
    for X_c, y_c in partitions:
        assert isinstance(X_c, np.ndarray)
        assert isinstance(y_c, np.ndarray)
        assert X_c.ndim == 2
        assert X_c.shape[1] == n_features
        assert y_c.ndim == 1
        assert X_c.shape[0] == y_c.shape[0]
        assert X_c.dtype == np.float64
        assert y_c.dtype == np.int64


def test_dirichlet_partition_covers_all_samples():
    """All samples must be distributed across clients (no overlap, no loss)."""
    n_classes, n_features, n_samples = (4, 3, 40)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=7)
    n_clients = 5
    partitions = dirichlet_partition(X, y, n_clients=n_clients, alpha=1.0, seed=7)
    total_samples = sum((X_c.shape[0] for X_c, y_c in partitions))
    assert total_samples == len(X)


def test_dirichlet_partition_determinism():
    """Two calls with same args and seed produce identical partitions."""
    n_classes, n_features, n_samples = (3, 4, 20)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=11)
    p1 = dirichlet_partition(X, y, n_clients=3, alpha=0.3, seed=11)
    p2 = dirichlet_partition(X, y, n_clients=3, alpha=0.3, seed=11)
    for (X1, y1), (X2, y2) in zip(p1, p2):
        assert np.array_equal(X1, X2)
        assert np.array_equal(y1, y2)


def test_dirichlet_partition_input_not_modified():
    """X and y must not be modified by dirichlet_partition."""
    n_classes, n_features, n_samples = (3, 4, 15)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=3)
    X_copy = X.copy()
    y_copy = y.copy()
    dirichlet_partition(X, y, n_clients=3, alpha=0.5, seed=3)
    assert np.array_equal(X, X_copy)
    assert np.array_equal(y, y_copy)


def test_dirichlet_partition_noniid_heterogeneity():
    """With small alpha, partitions should be highly non-uniform (strong heterogeneity)."""
    n_classes, n_features, n_samples = (3, 4, 300)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=13)
    n_clients = 5
    partitions = dirichlet_partition(X, y, n_clients=n_clients, alpha=0.01, seed=13)
    sizes = [X_c.shape[0] for X_c, y_c in partitions]
    mean_size = np.mean(sizes)
    max_ratio = max(sizes) / max(min(sizes), 1)
    assert max_ratio > 2.0, f'Expected high heterogeneity but max/min ratio is {max_ratio}'


def test_dirichlet_partition_labels_valid():
    """Each partition's labels must be a subset of original labels."""
    n_classes, n_features, n_samples = (4, 3, 30)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=21)
    partitions = dirichlet_partition(X, y, n_clients=4, alpha=1.0, seed=21)
    valid_labels = set(np.unique(y))
    for _, y_c in partitions:
        if y_c.size > 0:
            assert set(np.unique(y_c)).issubset(valid_labels)


def test_create_global_test_set_shapes_and_dtypes():
    """Output shapes and dtypes must match the declared interface."""
    n_classes, n_features, n_samples = (4, 5, 50)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=0)
    test_fraction = 0.2
    X_test, y_test = create_global_test_set(X, y, test_fraction, seed=0)
    assert X_test.ndim == 2
    assert X_test.shape[1] == n_features
    assert y_test.ndim == 1
    assert X_test.shape[0] == y_test.shape[0]
    assert X_test.dtype == np.float64
    assert y_test.dtype == np.int64


def test_create_global_test_set_size():
    """Test set size should be approximately test_fraction * len(y)."""
    n_classes, n_features, n_samples = (5, 3, 40)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=42)
    test_fraction = 0.25
    X_test, y_test = create_global_test_set(X, y, test_fraction, seed=42)
    assert X_test.shape[0] == int(np.floor(n_classes * n_samples * test_fraction))


def test_create_global_test_set_stratified():
    """Each class should be approximately equally represented in the test set."""
    n_classes, n_features, n_samples = (4, 3, 50)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=7)
    test_fraction = 0.2
    X_test, y_test = create_global_test_set(X, y, test_fraction, seed=7)
    counts = [int(np.sum(y_test == c)) for c in range(n_classes)]
    expected = int(np.floor(n_samples * test_fraction))
    for c in range(n_classes):
        assert counts[c] > 0, f'Class {c} has no samples in the test set'
    max_diff = max(counts) - min(counts)
    assert max_diff <= 1, f'Class counts are not approximately equal: {counts}, max diff {max_diff}'


def test_create_global_test_set_determinism():
    """Two calls with same args and seed produce identical test sets."""
    n_classes, n_features, n_samples = (3, 4, 30)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=5)
    X1, y1 = create_global_test_set(X, y, 0.2, seed=5)
    X2, y2 = create_global_test_set(X, y, 0.2, seed=5)
    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)


def test_create_global_test_set_different_seeds_differ():
    """Different seeds should produce different test sets."""
    n_classes, n_features, n_samples = (3, 4, 30)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=0)
    X1, y1 = create_global_test_set(X, y, 0.3, seed=1)
    X2, y2 = create_global_test_set(X, y, 0.3, seed=2)
    assert not np.array_equal(X1, X2)


def test_create_global_test_set_input_not_modified():
    """X and y must not be modified by create_global_test_set."""
    n_classes, n_features, n_samples = (3, 4, 20)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=9)
    X_copy = X.copy()
    y_copy = y.copy()
    create_global_test_set(X, y, 0.2, seed=9)
    assert np.array_equal(X, X_copy)
    assert np.array_equal(y, y_copy)


def test_create_global_test_set_nonzero():
    """Test set must not be empty for reasonable fractions."""
    n_classes, n_features, n_samples = (3, 4, 30)
    X, y = generate_synthetic_data(n_classes, n_features, n_samples, seed=1)
    X_test, y_test = create_global_test_set(X, y, 0.1, seed=1)
    assert X_test.shape[0] > 0
