import numpy as np
import pytest

from fed_prox.data import generate_data, split_non_iid
from fed_prox.parameters import N_CLIENTS, N_SAMPLES_PER_CLIENT, DIM_FEATURES, N_CLASSES, LAMBDA_D


def test_generate_data_shape():
    X, y = generate_data(42)
    assert X.shape == (N_CLIENTS * N_SAMPLES_PER_CLIENT, DIM_FEATURES)
    assert y.shape == (N_CLIENTS * N_SAMPLES_PER_CLIENT,)


def test_generate_data_types():
    X, y = generate_data(42)
    assert X.dtype == np.float64
    assert y.dtype == np.uint8


def test_generate_data_labels_range():
    X, y = generate_data(42)
    # Values must be in [0, N_CLASSES)
    assert y.min() >= 0
    assert y.max() < N_CLASSES


def test_generate_data_determinism():
    X1, y1 = generate_data(123)
    X2, y2 = generate_data(123)
    assert np.array_equal(X1, X2)
    assert np.array_equal(y1, y2)


def test_generate_data_different_seeds_differ():
    X1, y1 = generate_data(1)
    X2, y2 = generate_data(2)
    assert not np.array_equal(X1, X2)


def test_split_non_iid_shape():
    X, y = generate_data(42)
    shards = split_non_iid(X, y, N_CLIENTS, LAMBDA_D, 42)
    assert len(shards) == N_CLIENTS
    total_samples = 0
    for X_c, y_c in shards:
        assert X_c.dtype == np.float64
        assert y_c.dtype == np.uint8
        assert X_c.shape[1] == DIM_FEATURES
        assert X_c.shape[0] == X_c.shape[0]
        total_samples += X_c.shape[0]
    assert total_samples == X.shape[0]


def test_split_non_iid_determinism():
    X, y = generate_data(42)
    shards1 = split_non_iid(X, y, N_CLIENTS, LAMBDA_D, 99)
    shards2 = split_non_iid(X, y, N_CLIENTS, LAMBDA_D, 99)
    for (X1_c, y1_c), (X2_c, y2_c) in zip(shards1, shards2):
        assert np.array_equal(X1_c, X2_c)
        assert np.array_equal(y1_c, y2_c)


def test_split_non_iid_preserves_labels():
    X, y = generate_data(42)
    shards = split_non_iid(X, y, N_CLIENTS, LAMBDA_D, 42)
    all_labels = np.concatenate([y_c for _, y_c in shards])
    # Check that the multiset of labels is preserved
    assert np.array_equal(np.sort(all_labels), np.sort(y))


def test_split_non_iid_non_iid():
    X, y = generate_data(42)
    # Small lambda_d means high heterogeneity (less uniform)
    # Use a very small lambda to ensure non-IID
    lambda_small = 0.1 
    shards = split_non_iid(X, y, N_CLIENTS, lambda_small, 42)
    
    # Calculate class proportions for each client
    proportions = []
    for X_c, y_c in shards:
        if len(y_c) > 0:
            props = np.zeros(N_CLASSES)
            for cls in range(N_CLASSES):
                props[cls] = np.sum(y_c == cls) / len(y_c)
            proportions.append(props)
    
    # Check if clients are different (non-IID)
    # A simple metric: variance of the proportions should be non-zero and significant
    # If it were IID, proportions would be roughly the same for all.
    # We check that not all clients have the exact same class distribution.
    
    # A stronger test: check that the sum of squared differences between client distributions and global distribution is positive
    global_props = np.zeros(N_CLASSES)
    for cls in range(N_CLASSES):
        global_props[cls] = np.sum(y == cls) / len(y)
    
    diff_sum = 0.0
    for props in proportions:
        diff_sum += np.sum((props - global_props) ** 2)
    
    # With low lambda and sufficient data, this should be significantly > 0
    assert diff_sum > 1e-6


def test_split_non_iid_empty_shards_allowed():
    X, y = generate_data(42)
    # With high heterogeneity (low lambda), it is possible for a client to get 0 samples of a class
    # Or potentially 0 samples total if we have enough clients and few samples? 
    # N_CLIENTS * N_SAMPLES_PER_CLIENT is usually large enough.
    # Just ensure it doesn't crash with extreme parameters
    shards = split_non_iid(X, y, 2, 0.01, 42)
    assert len(shards) == 2
