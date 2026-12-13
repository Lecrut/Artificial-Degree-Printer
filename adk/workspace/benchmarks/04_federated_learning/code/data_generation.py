"""Generates synthetic multi-class classification data and partitions it among clients using Dirichlet-distributed label skew."""
import numpy as np
from parameters import N_SAMPLES, N_FEATURES, N_CLASSES, TEST_FRACTION, SEEDS
DEFAULT_SEED: int = SEEDS[0]

def generate_dataset(n_samples: int=N_SAMPLES, n_features: int=N_FEATURES, n_classes: int=N_CLASSES, seed: int=DEFAULT_SEED) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generates a synthetic multi-class classification dataset using multivariate Gaussian class-conditional distributions and returns a 4-tuple (X_train, y_train, X_test, y_test). X_train and X_test are numpy arrays of shape (n_train, n_features) and (n_test, n_features) respectively; y_train and y_test are integer label arrays of shape (n_train,) and (n_test,) with values in [0, n_classes). The test set size is determined by TEST_FRACTION (proportion of n_samples). Class centroids are drawn from a standard normal distribution scaled so classes are separable but not trivially so. Two calls with the same seed produce identical arrays. Edge cases: n_samples < n_classes yields at least one sample per class; n_features == 1 is valid."""
    rng = np.random.default_rng(seed)
    centroids = rng.standard_normal((n_classes, n_features)) * 3.0
    n_test = max(int(n_samples * TEST_FRACTION), 1)
    n_train = max(n_samples - n_test, n_classes)
    actual_total = n_train + n_test
    samples_per_class = [actual_total // n_classes] * n_classes
    for i in range(actual_total % n_classes):
        samples_per_class[i] += 1
    y_parts: list[np.ndarray] = []
    X_parts: list[np.ndarray] = []
    for c in range(n_classes):
        A = rng.standard_normal((n_features, n_features))
        cov = A.T @ A / n_features + np.eye(n_features) * 0.5
        L = np.linalg.cholesky(cov)
        samples = rng.standard_normal((samples_per_class[c], n_features)) @ L.T + centroids[c]
        X_parts.append(samples)
        y_parts.append(np.full(samples_per_class[c], c, dtype=np.int64))
    X_all = np.concatenate(X_parts, axis=0)
    y_all = np.concatenate(y_parts, axis=0)
    indices = rng.permutation(actual_total)
    X_all = X_all[indices]
    y_all = y_all[indices]
    X_train = X_all[:n_train]
    y_train = y_all[:n_train]
    X_test = X_all[n_train:n_train + n_test]
    y_test = y_all[n_train:n_train + n_test]
    return (X_train, y_train, X_test, y_test)

def partition_dirichlet(X: np.ndarray, y: np.ndarray, n_clients: int, alpha: float, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Partitions the dataset (X, y) among n_clients clients by sampling per-class Dirichlet proportions with concentration parameter alpha. Each client receives a non-empty subset: for each class, a proportion is drawn from Dirichlet(alpha * ones(n_clients)) and samples of that class are allocated proportionally (floor with remainder distributed greedily). Returns a list of length n_clients where each element is a tuple (client_X, client_y): client_X is a numpy array of shape (n_i, n_features) and client_y is an integer array of shape (n_i,) with labels in [0, n_classes). When alpha approaches 0 the partition is highly non-IID (each client sees mostly one class); when alpha is large the partition approaches uniform random splitting. Each client is guaranteed to receive at least one sample. Two calls with the same seed, same X/y content and same parameters produce identical partitions. Edge cases: n_clients > number of samples is not guaranteed to give every client data but will not raise; alpha must be positive."""
    rng = np.random.default_rng(seed)
    n_samples: int = len(X)
    n_classes_val: int = int(y.max()) + 1
    client_counts: list[int] = [0] * n_clients
    class_indices: dict[int, list[int]] = {}
    for cls in range(n_classes_val):
        class_indices[cls] = []
    for idx in range(n_samples):
        class_indices[int(y[idx])].append(int(idx))
    for cls in range(n_classes_val):
        class_indices[cls] = rng.permutation(class_indices[cls]).tolist()
    client_samples: dict[int, list[int]] = {c: [] for c in range(n_clients)}
    for cls in range(n_classes_val):
        indices = class_indices[cls]
        n_cls: int = len(indices)
        if n_cls == 0:
            continue
        proportions = rng.dirichlet([alpha] * n_clients)
        raw_counts = proportions * n_cls
        floor_counts = np.floor(raw_counts).astype(int)
        remainder = n_cls - int(np.sum(floor_counts))
        fractional_parts = raw_counts - floor_counts
        extra_order = np.argsort(-fractional_parts)
        client_alloc: list[int] = floor_counts.tolist()
        for i in range(remainder):
            client_alloc[extra_order[i]] += 1
        offset: int = 0
        for c in range(n_clients):
            count: int = client_alloc[c]
            if offset + count <= n_cls:
                client_samples[c].extend(indices[offset:offset + count])
            offset += count
        if offset < n_cls:
            remaining_idx: int = n_cls - offset
            client_samples[0].extend(indices[offset:offset + remaining_idx])
        for c in range(n_clients):
            client_counts[c] += client_alloc[c] if c < len(client_alloc) else 0
    for c in range(n_clients):
        if len(client_samples[c]) == 0:
            donor = max(range(n_clients), key=lambda k: len(client_samples[k]))
            if len(client_samples[donor]) > 0:
                stolen_idx = client_samples[donor].pop()
                client_samples[c].append(stolen_idx)
    result: list[tuple[np.ndarray, np.ndarray]] = []
    for c in range(n_clients):
        sorted_idx = sorted(client_samples[c])
        client_X = X[sorted_idx].copy()
        client_y = y[sorted_idx].copy()
        result.append((client_X, client_y))
    return result
