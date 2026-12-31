"""Generate synthetic multiclass logistic-regression data, partition it across clients using a Dirichlet distribution with configurable concentration, and create a held-out global test set."""
import numpy as np
from numpy.typing import NDArray
from sklearn.utils import resample
import parameters

def generate_synthetic_data(n_classes: int, n_features: int, n_samples_per_class: int, seed: int) -> tuple[NDArray[np.float64], NDArray[np.int64]]:
    """Generate a synthetic multiclass dataset by sampling from isotropic unit-Gaussian class-conditional distributions centered at deterministic equi-spaced points on a sphere of radius 3 in the n_features-dimensional space. Returns (X, y) where X is an ndarray of shape (n_classes * n_samples_per_class, n_features) and dtype float64, with rows ordered by class label (all samples of class 0 first, then class 1, etc.). y is an ndarray of shape (n_classes * n_samples_per_class,) and dtype int64, containing integer class labels from 0 to n_classes - 1. Two calls with the same arguments and seed produce identical arrays. The function does not import or reference parameters.py; all dimensions are passed as arguments."""
    rng = np.random.default_rng(seed)
    sphere_radius = 3.0
    angles = np.linspace(0.0, 2.0 * np.pi, n_classes, endpoint=False)
    centers = np.zeros((n_classes, n_features), dtype=np.float64)
    centers[:, 0] = sphere_radius * np.cos(angles)
    centers[:, 1] = sphere_radius * np.sin(angles)
    x_parts: list[NDArray[np.float64]] = []
    y_parts: list[NDArray[np.int64]] = []
    for k in range(n_classes):
        x_parts.append(rng.standard_normal((n_samples_per_class, n_features)) + centers[k])
        y_parts.append(np.full(n_samples_per_class, k, dtype=np.int64))
    X = np.concatenate(x_parts, axis=0).astype(np.float64)
    y = np.concatenate(y_parts, axis=0).astype(np.int64)
    return (X, y)

def dirichlet_partition(X: NDArray[np.float64], y: NDArray[np.int64], n_clients: int, alpha: float, seed: int) -> list[tuple[NDArray[np.float64], NDArray[np.int64]]]:
    """Partition the (X, y) dataset into n_clients non-overlapping subsets using the Dirichlet allocation method. For each class, samples are shuffled proportionally (using np.random.default_rng(seed) with spawn-per-class sub-seeds for reproducibility) and a fraction vector drawn from np.random.Generator.dirichlet(alpha * ones) assigns each fraction to a client in order. Returns a list of length n_clients where each element is (X_client, y_client): X_client is an ndarray of shape (n_k, n_features) float64 and y_client an ndarray of shape (n_k,) int64, where n_k is the number of samples assigned to that client. A client may receive zero samples of a given class; some clients may end up with very few total samples when alpha is small (strong heterogeneity). Clients are not guaranteed to have equal total sample counts. X and y are not modified. Two calls with the same arguments and seed produce identical partitions. If n_clients equals 1, the single element contains the full dataset."""
    n_features: int = X.shape[1]
    client_parts: list[tuple[list[NDArray[np.float64]], list[NDArray[np.int64]]]] = [([], []) for _ in range(n_clients)]
    root_rng = np.random.default_rng(seed)
    for k in range(int(y.max()) + 1):
        class_indices: NDArray[np.int64] = np.where(y == k)[0]
        class_count: int = len(class_indices)
        child_rng: np.random.Generator = root_rng.spawn(1)[0]
        perm: NDArray[np.int64] = child_rng.permutation(class_count)
        shuffled: NDArray[np.int64] = class_indices[perm]
        child_rng2: np.random.Generator = root_rng.spawn(1)[0]
        fractions: NDArray[np.float64] = child_rng2.dirichlet(np.full(n_clients, alpha))
        counts: list[int] = np.maximum((fractions * class_count).astype(np.int64), 0).tolist()
        assigned: int = 0
        for ci in range(n_clients):
            if ci < n_clients - 1:
                n_take: int = counts[ci]
            else:
                n_take: int = class_count - assigned
            chunk: NDArray[np.int64] = shuffled[assigned:assigned + n_take]
            client_parts[ci][0].append(X[chunk].astype(np.float64))
            client_parts[ci][1].append(y[chunk].astype(np.int64))
            assigned += n_take
    result: list[tuple[NDArray[np.float64], NDArray[np.int64]]] = []
    for x_parts, y_parts in client_parts:
        if x_parts:
            X_c: NDArray[np.float64] = np.concatenate(x_parts, axis=0).astype(np.float64)
            y_c: NDArray[np.int64] = np.concatenate(y_parts, axis=0).astype(np.int64)
        else:
            X_c = np.empty((0, n_features), dtype=np.float64)
            y_c = np.empty((0,), dtype=np.int64)
        result.append((X_c, y_c))
    return result

def create_global_test_set(X: NDArray[np.float64], y: NDArray[np.int64], test_fraction: float, seed: int) -> tuple[NDArray[np.float64], NDArray[np.int64]]:
    """Carve a stratified global test set from (X, y) by drawing approximately test_fraction * len(y) samples per class without replacement, using sklearn.utils.resample with n_samples equal to floor(count_per_class * test_fraction) and a shared random_state derived from seed. Returns (X_test, y_test) where X_test is an ndarray of shape (n_test, n_features) float64 and y_test an ndarray of shape (n_test,) int64. Each class is equally represented. X and y are not modified. Two calls with the same arguments and seed produce identical test sets. The returned test set is used for evaluating the global model each round in the federated loop. The caller is responsible for removing these samples from the training pool before calling dirichlet_partition."""
    rng = np.random.default_rng(seed)
    n_features: int = X.shape[1]
    x_test_parts: list[NDArray[np.float64]] = []
    y_test_parts: list[NDArray[np.int64]] = []
    for k in range(int(y.max()) + 1):
        class_indices: NDArray[np.int64] = np.where(y == k)[0]
        class_count: int = len(class_indices)
        n_test_k: int = int(np.floor(class_count * test_fraction))
        if n_test_k == 0:
            continue
        indices_sample: NDArray[np.int64] = np.asarray(resample(class_indices, n_samples=n_test_k, replace=False, random_state=int(rng.integers(0, 2 ** 31)))).astype(np.int64)
        x_test_parts.append(X[indices_sample].astype(np.float64))
        y_test_parts.append(y[indices_sample].astype(np.int64))
    if x_test_parts:
        X_test: NDArray[np.float64] = np.concatenate(x_test_parts, axis=0).astype(np.float64)
        y_test: NDArray[np.int64] = np.concatenate(y_test_parts, axis=0).astype(np.int64)
    else:
        X_test = np.empty((0, n_features), dtype=np.float64)
        y_test = np.empty((0,), dtype=np.int64)
    return (X_test, y_test)
