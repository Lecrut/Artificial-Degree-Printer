"""Generate synthetic multiclass classification data and partition it across clients using a Dirichlet distribution to simulate non-IID statistical heterogeneity in a federated learning setting."""
from parameters import N_CLIENTS, N_SAMPLES, N_FEATURES, N_CLASSES, CLASS_WEIGHTS, TEST_FRACTION
import numpy as np
from typing import Any

def generate_data(n_samples: int, n_features: int, n_classes: int, seed: int) -> tuple:
    """Generate synthetic multiclass classification data. Returns a tuple (X, y) where X is a numpy array of shape (n_samples, n_features) containing feature values drawn from a standard normal distribution, and y is a numpy array of shape (n_samples,) with integer class labels in {0, 1, ..., n_classes-1}. Class labels are assigned according to the probability distribution given by CLASS_WEIGHTS from parameters.py. The function is deterministic for a given seed value: two calls with identical arguments produce identical arrays."""
    rng = np.random.default_rng(seed)
    X = rng.standard_normal(size=(n_samples, n_features))
    weights = np.asarray(CLASS_WEIGHTS[:n_classes], dtype=np.float64)
    weights = weights / weights.sum()
    y = rng.choice(n_classes, size=n_samples, p=weights)
    return (X, y)

def dirichlet_partition(indices: np.ndarray, labels: np.ndarray, n_clients: int, alpha: float, seed: int) -> list:
    """Partition data indices across clients using the Dirichlet distribution to simulate statistical heterogeneity. For each class label independently, a Dirichlet sample of dimension n_clients with concentration parameter alpha is drawn; samples for that class are then proportionally assigned to clients based on the Dirichlet proportions. Lower alpha values produce more heterogeneous (skewed) partitions. Returns a list of length n_clients where each element is a numpy array of sample indices (into the original dataset) assigned to that client. A client may receive zero samples if the Dirichlet draw assigns a negligible proportion. The function is deterministic for a given seed value."""
    rng = np.random.default_rng(seed)
    partitions: list[list[int]] = [[] for _ in range(n_clients)]
    unique_classes = np.unique(labels)
    for c in unique_classes:
        class_mask = labels == c
        class_indices = indices[class_mask]
        proportions = rng.dirichlet(np.full(n_clients, alpha))
        counts = np.floor(proportions * len(class_indices)).astype(int)
        remainder = len(class_indices) - counts.sum()
        if remainder > 0:
            fractional_part = proportions * len(class_indices) - counts
            top_clients = np.argsort(-fractional_part)[:remainder]
            counts[top_clients] += 1
        start = 0
        for i in range(n_clients):
            end = start + counts[i]
            partitions[i].extend(class_indices[start:end].tolist())
            start = end
    return [np.array(p, dtype=int) for p in partitions]

def get_federated_dataset(alpha: float, seed: int) -> tuple:
    """Generate a complete federated dataset by calling generate_data with the constants from parameters.py, splitting the data into train and test sets (test fraction given by TEST_FRACTION), and partitioning the training indices across N_CLIENTS clients via dirichlet_partition. Returns a tuple (X_train, y_train, X_test, y_test, client_partitions) where X_train is a numpy array of shape (n_train, n_features), y_train is a numpy array of shape (n_train,), X_test is a numpy array of shape (n_test, n_features), y_test is a numpy array of shape (n_test,), and client_partitions is a list of length N_CLIENTS where each element is a numpy array of indices into the training data. The function is deterministic for a given seed value."""
    X, y = generate_data(N_SAMPLES, N_FEATURES, N_CLASSES, seed)
    rng = np.random.default_rng(seed)
    shuffled_indices = rng.permutation(N_SAMPLES)
    n_test = int(N_SAMPLES * TEST_FRACTION)
    test_indices = shuffled_indices[:n_test]
    train_indices_orig = shuffled_indices[n_test:]
    X_test = X[test_indices]
    y_test = y[test_indices]
    X_train = X[train_indices_orig]
    y_train = y[train_indices_orig]
    train_indices = np.arange(len(X_train))
    client_partitions = dirichlet_partition(train_indices, y_train, N_CLIENTS, alpha, seed)
    return (X_train, y_train, X_test, y_test, client_partitions)
