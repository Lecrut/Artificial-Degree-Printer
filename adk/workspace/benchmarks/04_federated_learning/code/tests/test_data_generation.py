import pytest
import numpy as np
from data_generation import generate_dataset, partition_dirichlet, DEFAULT_SEED


def test_generate_dataset_returns_correct_shapes():
    n_samples, n_features, n_classes = 100, 3, 4
    X_train, y_train, X_test, y_test = generate_dataset(n_samples, n_features, n_classes, seed=42)

    assert isinstance(X_train, np.ndarray)
    assert isinstance(y_train, np.ndarray)
    assert isinstance(X_test, np.ndarray)
    assert isinstance(y_test, np.ndarray)

    assert X_train.ndim == 2 and X_train.shape[1] == n_features
    assert X_test.ndim == 2 and X_test.shape[1] == n_features
    assert y_train.ndim == 1
    assert y_test.ndim == 1
    assert X_train.shape[0] == y_train.shape[0]
    assert X_test.shape[0] == y_test.shape[0]
    assert X_train.shape[0] + X_test.shape[0] == n_samples


def test_generate_dataset_labels_valid_range():
    n_samples, n_features, n_classes = 50, 3, 4
    X_train, y_train, X_test, y_test = generate_dataset(n_samples, n_features, n_classes, seed=7)

    assert set(np.unique(y_train)).issubset(set(range(n_classes)))
    assert set(np.unique(y_test)).issubset(set(range(n_classes)))


def test_generate_dataset_determinism():
    params = dict(n_samples=80, n_features=4, n_classes=3, seed=123)
    r1 = generate_dataset(**params)
    r2 = generate_dataset(**params)

    for a, b in zip(r1, r2):
        np.testing.assert_array_equal(a, b)


def test_generate_dataset_single_feature():
    n_samples, n_features, n_classes = 40, 1, 2
    X_train, y_train, X_test, y_test = generate_dataset(n_samples, n_features, n_classes, seed=99)

    assert X_train.shape[1] == 1
    assert X_test.shape[1] == 1
    assert y_train.shape[0] == X_train.shape[0]


def test_generate_dataset_few_samples_per_class():
    n_samples, n_features, n_classes = 4, 2, 4
    X_train, y_train, X_test, y_test = generate_dataset(n_samples, n_features, n_classes, seed=55)

    total_y = np.concatenate([y_train, y_test])
    assert np.all(total_y < n_classes)
    assert np.all(total_y >= 0)


def test_partition_dirichlet_returns_correct_length():
    rng = np.random.default_rng(0)
    X = rng.standard_normal((60, 3))
    y = rng.integers(0, 3, size=60)

    result = partition_dirichlet(X, y, n_clients=5, alpha=0.5, seed=42)

    assert isinstance(result, list)
    assert len(result) == 5


def test_partition_dirichlet_preserves_all_samples():
    rng = np.random.default_rng(1)
    X = rng.standard_normal((50, 4))
    y = rng.integers(0, 3, size=50)

    result = partition_dirichlet(X, y, n_clients=4, alpha=1.0, seed=99)

    total_X = np.concatenate([client_X for client_X, _ in result], axis=0)
    total_y = np.concatenate([client_y for _, client_y in result], axis=0)

    assert total_X.shape[0] == 50
    assert total_y.shape[0] == 50
    assert total_X.shape[1] == 4
    np.testing.assert_array_equal(np.sort(total_y), np.sort(y))


def test_partition_dirichlet_determinism():
    rng = np.random.default_rng(2)
    X = rng.standard_normal((40, 2))
    y = rng.integers(0, 3, size=40)

    r1 = partition_dirichlet(X, y, n_clients=3, alpha=0.5, seed=77)
    r2 = partition_dirichlet(X, y, n_clients=3, alpha=0.5, seed=77)

    for (Xa, ya), (Xb, yb) in zip(r1, r2):
        np.testing.assert_array_equal(Xa, Xb)
        np.testing.assert_array_equal(ya, yb)


def test_partition_dirichlet_each_client_has_data():
    rng = np.random.default_rng(3)
    X = rng.standard_normal((30, 2))
    y = rng.integers(0, 3, size=30)

    result = partition_dirichlet(X, y, n_clients=3, alpha=1.0, seed=55)

    for client_X, client_y in result:
        assert client_X.shape[0] > 0
        assert client_y.shape[0] > 0
        assert client_X.shape[0] == client_y.shape[0]


def test_partition_dirichlet_labels_valid():
    rng = np.random.default_rng(4)
    X = rng.standard_normal((45, 3))
    y = rng.integers(0, 4, size=45)

    result = partition_dirichlet(X, y, n_clients=5, alpha=0.3, seed=11)

    for _, client_y in result:
        assert np.all((client_y >= 0) & (client_y < 4))


def test_partition_dirichlet_low_alpha_non_iid():
    """With very small alpha, each client should see mostly one class."""
    n_classes = 4
    n_per_class = 50
    rng = np.random.default_rng(10)
    X = rng.standard_normal((n_classes * n_per_class, 3))
    y = np.repeat(np.arange(n_classes), n_per_class)

    result = partition_dirichlet(X, y, n_clients=4, alpha=0.01, seed=22)

    # At least one client should have a dominant class (> 60% of its data)
    has_dominant = False
    for client_X, client_y in result:
        if client_y.size == 0:
            continue
        counts = np.bincount(client_y, minlength=n_classes)
        if np.max(counts) / np.sum(counts) > 0.6:
            has_dominant = True
            break
    assert has_dominant, "Expected at least one client to see mostly one class with alpha=0.01"


def test_default_seed_is_int():
    assert isinstance(DEFAULT_SEED, int)


def test_generate_dataset_with_default_params():
    """Test that generate_dataset works with no arguments (defaults)."""
    result = generate_dataset()
    assert len(result) == 4
    X_train, y_train, X_test, y_test = result
    assert X_train.ndim == 2
    assert y_train.ndim == 1
