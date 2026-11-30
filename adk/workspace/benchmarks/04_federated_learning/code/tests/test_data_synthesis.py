import numpy as np
import pytest
from data_synthesis import generate_synthetic_data, split_train_test

def test_generate_synthetic_data_deterministic_and_shapes():
    """Test that generate_synthetic_data is deterministic and returns correct shapes."""
    num_clients = 3
    num_samples = 30
    dim_features = 4
    num_classes = 2
    dirichlet_alpha = 0.5
    seed = 42
    X_list1, y_list1 = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    assert isinstance(X_list1, list)
    assert isinstance(y_list1, list)
    assert len(X_list1) == num_clients
    assert len(y_list1) == num_clients
    total_samples = 0
    for i in range(num_clients):
        assert isinstance(X_list1[i], np.ndarray)
        assert isinstance(y_list1[i], np.ndarray)
        assert X_list1[i].shape[1] == dim_features
        assert y_list1[i].shape[0] == y_list1[i].shape[0]
        total_samples += X_list1[i].shape[0]
    assert total_samples == num_samples
    X_list2, y_list2 = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    for i in range(num_clients):
        assert np.array_equal(X_list1[i], X_list2[i])
        assert np.array_equal(y_list1[i], y_list2[i])

def test_generate_synthetic_data_labels_range():
    """Test that generated labels are within valid range [0, num_classes)."""
    num_clients = 2
    num_samples = 10
    dim_features = 3
    num_classes = 3
    dirichlet_alpha = 1.0
    seed = 123
    X_list, y_list = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    for i in range(num_clients):
        if y_list[i].size > 0:
            min_label = int(np.min(y_list[i]))
            max_label = int(np.max(y_list[i]))
            assert 0 <= min_label < num_classes
            assert 0 <= max_label < num_classes

def test_split_train_test_shapes_and_consistency():
    """Test that split_train_test correctly partitions data."""
    num_clients = 2
    num_samples = 20
    dim_features = 5
    num_classes = 2
    dirichlet_alpha = 0.5
    seed = 10
    X_list, y_list = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    test_size = 0.2
    result = split_train_test((X_list, y_list), test_size)
    assert 'train' in result
    assert 'test' in result
    X_train_list, y_train_list = result['train']
    X_test_list, y_test_list = result['test']
    assert len(X_train_list) == num_clients
    assert len(y_train_list) == num_clients
    assert len(X_test_list) == num_clients
    assert len(y_test_list) == num_clients
    for i in range(num_clients):
        n_orig = X_list[i].shape[0]
        n_train = X_train_list[i].shape[0]
        n_test = X_test_list[i].shape[0]
        assert n_train + n_test == n_orig
        assert X_train_list[i].shape[1] == dim_features
        assert X_test_list[i].shape[1] == dim_features
        assert y_train_list[i].shape[0] == n_train
        assert y_test_list[i].shape[0] == n_test

def test_split_train_test_no_overlap():
    """Test that train and test sets for a client do not overlap."""
    num_clients = 1
    num_samples = 10
    dim_features = 2
    num_classes = 2
    dirichlet_alpha = 1.0
    seed = 5
    X_list, y_list = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    X_unique = np.arange(num_samples * dim_features).reshape(num_samples, dim_features).astype(float)
    y_unique = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])
    X_list[0] = X_unique
    y_list[0] = y_unique
    test_size = 0.3
    result = split_train_test((X_list, y_list), test_size)
    X_train_list, y_train_list = result['train']
    X_test_list, y_test_list = result['test']
    X_train = X_train_list[0]
    X_test = X_test_list[0]
    for i in range(X_test.shape[0]):
        test_row = X_test[i]
        found_in_train = False
        for j in range(X_train.shape[0]):
            if np.allclose(test_row, X_train[j]):
                found_in_train = True
                break
        assert not found_in_train, 'Found overlapping sample in train and test sets'

def test_split_train_test_edge_case_single_sample():
    """Test split_train_test with minimal data."""
    num_clients = 1
    num_samples = 1
    dim_features = 2
    num_classes = 2
    dirichlet_alpha = 1.0
    seed = 1
    X_list, y_list = generate_synthetic_data(num_clients=num_clients, num_samples=num_samples, dim_features=dim_features, num_classes=num_classes, dirichlet_alpha=dirichlet_alpha, seed=seed)
    result = split_train_test((X_list, y_list), 0.5)
    X_train_list, y_train_list = result['train']
    X_test_list, y_test_list = result['test']
    X_train = X_train_list[0]
    y_train = y_train_list[0]
    X_test = X_test_list[0]
    y_test = y_test_list[0]
    assert X_train.shape[0] + X_test.shape[0] == 1
    assert y_train.shape[0] + y_test.shape[0] == 1
