"""Generates a synthetic multi-class logistic-regression dataset and partitions it across clients using a Dirichlet distribution to control the degree of statistical heterogeneity."""
import numpy as np
from random import Random
from fl_parameters import N_CLASSES, N_FEATURES, N_SAMPLES_TOTAL

def generate_data(n_features: int, n_classes: int, n_samples: int) -> tuple[np.ndarray, np.ndarray]:
    """Generates a synthetic multi-class classification dataset whose class-conditional distributions are Gaussian with distinct class centers, making logistic regression a well-suited model. Each class center is a vector of length n_features drawn independently from a standard normal distribution using a Random(n_classes) seeded PRNG, so two calls with the same n_classes produce identical class centers regardless of other state. Feature vectors are drawn from N(center_c, I) where center_c is the center of the assigned class and I is the identity matrix. Samples are assigned to classes uniformly at random (equal class proportions), and the full dataset is shuffled. Returns (X, y) where X is a float64 array of shape (n_samples, n_features) and y is an int64 array of shape (n_samples,) with values in [0, n_classes-1]. Edge case: n_samples < n_classes may produce classes with very few samples but will not raise an error."""
    rng = Random(n_classes)
    centers = np.array([rng.gauss(0.0, 1.0) for _ in range(n_features * n_classes)]).reshape(n_classes, n_features)
    y = np.array([rng.randint(0, n_classes - 1) for _ in range(n_samples)], dtype=np.int64)
    X = np.empty((n_samples, n_features), dtype=np.float64)
    for c in range(n_classes):
        mask = y == c
        n_c = int(mask.sum())
        if n_c > 0:
            X[mask] = centers[c] + np.array([rng.gauss(0.0, 1.0) for _ in range(n_c * n_features)]).reshape(n_c, n_features)
    indices = list(range(n_samples))
    rng.shuffle(indices)
    return (X[indices], y[indices])

def partition_dirichlet(X: np.ndarray, y: np.ndarray, n_clients: int, alpha: float) -> list[tuple[np.ndarray, np.ndarray]]:
    """Partitions a dataset across n_clients clients using a Dirichlet distribution with concentration parameter alpha to control statistical heterogeneity. For each class, the indices of samples belonging to that class are permuted and then split into n_clients contiguous blocks, where block sizes are determined by sampling proportions from Dirichlet([alpha] * n_clients). Each client receives all samples of every class assigned to its block, producing a heterogeneous local distribution whose skew increases as alpha decreases. When alpha approaches zero, the partition becomes highly non-IID (most data concentrated on a few clients); when alpha is large, the partition approaches a uniform (IID) split. Returns a list of length n_clients where each element is a tuple (X_i, y_i) with X_i of shape (n_i, n_features), y_i of shape (n_i,), and n_i the number of samples for that client (may be zero if the Dirichlet draw assigns an extremely small proportion). If n_i is zero, X_i has shape (0, n_features) and y_i has shape (0,). The union of all client subsets covers every sample in the input exactly once. Deterministic given the same numpy random state."""
    n_samples_total = X.shape[0]
    n_features = X.shape[1]
    client_indices: list[list[int]] = [[] for _ in range(n_clients)]
    for c in range(int(y.max()) + 1):
        mask = y == c
        class_indices = np.where(mask)[0]
        if len(class_indices) == 0:
            continue
        class_indices = np.random.permutation(class_indices)
        proportions = np.random.dirichlet([alpha] * n_clients)
        boundaries = np.cumsum(proportions)[:-1]
        split_points = (boundaries * len(class_indices)).astype(int)
        split_points = sorted(set(split_points))
        split_points = [sp for sp in split_points if 0 < sp < len(class_indices)]
        split_indices = np.split(class_indices, split_points)
        if len(split_indices) == n_clients:
            for k in range(n_clients):
                client_indices[k].extend(split_indices[k].tolist())
        else:
            for i, idx in enumerate(class_indices.tolist()):
                client_indices[i % n_clients].append(idx)
    result: list[tuple[np.ndarray, np.ndarray]] = []
    for k in range(n_clients):
        idx = np.array(sorted(client_indices[k]), dtype=np.intp)
        result.append((X[idx], y[idx]))
    return result
