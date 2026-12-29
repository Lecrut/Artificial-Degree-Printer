"""Generates synthetic multiclass classification data via sklearn.datasets.make_classification, partitions it among clients using Dirichlet distribution with configurable alpha levels, and returns per-client train/val/test splits plus a global test set."""
import numpy as np
from sklearn.datasets import make_classification
from academic_blueprint.parameters import VAL_FRACTION
_VAL_FRACTION: float = VAL_FRACTION

def generate_dataset(n_samples: int, n_features: int, n_classes: int, seed: int) -> dict:
    """Generate a synthetic multiclass classification dataset using sklearn.datasets.make_classification with class_sep=1.0 and shuffle=True. Returns a dict with keys 'X' (np.ndarray of shape (n_samples, n_features), dtype float64) and 'y' (np.ndarray of shape (n_samples,), dtype int with values in [0, n_classes)). The same seed always produces the same dataset. Edge cases: if n_samples is smaller than n_classes, the call raises ValueError."""
    if n_samples < n_classes:
        raise ValueError(f'n_samples ({n_samples}) must be at least n_classes ({n_classes}).')
    _n_informative = max(n_classes, 2)
    _n_clusters = 1 if n_classes * 1 > 2 ** _n_informative else 2
    X, y = make_classification(n_samples=n_samples, n_features=n_features, n_classes=n_classes, n_informative=_n_informative, n_clusters_per_class=_n_clusters, class_sep=1.0, shuffle=True, random_state=seed)
    return {'X': X.astype(np.float64), 'y': y.astype(int)}

def partition_dirichlet(dataset: dict, n_clients: int, alpha: float, seed: int) -> list[dict]:
    """Partition the dataset among n_clients clients using a Dirichlet distribution with concentration parameter alpha. Each sample is independently assigned to one client: for each class, draw a probability vector from Dirichlet(alpha * ones(n_clients)) and assign class members to clients according to that vector. Each client receives a train/val/test split where val and test fractions are each VAL_FRACTION (0.15) of the client's samples and train is the remainder; the split within a client is a random shuffle using the given seed. A client may end up with zero samples (especially at low alpha); in that case all three arrays are empty (shape (0, n_features)). Returns a list of n_clients dicts, each with keys 'X_train', 'y_train', 'X_val', 'y_val', 'X_test', 'y_test' (np.ndarray subsets; X arrays shape (n_i, n_features), y arrays shape (n_i,), dtype int). The same seed always produces the same partition. Edge cases: if n_clients <= 0 raises ValueError; if dataset['y'] is empty returns a list of n_clients empty dicts."""
    if n_clients <= 0:
        raise ValueError(f'n_clients must be positive, got {n_clients}.')
    X: np.ndarray = dataset['X']
    y: np.ndarray = dataset['y']
    if len(X) == 0 or len(y) == 0:
        n_features: int = X.shape[1] if X.ndim == 2 else 0
        return [_make_client_empty_dict(n_features) for _ in range(n_clients)]
    rng = np.random.default_rng(seed)
    X = np.asarray(X, dtype=np.float64)
    y = np.asarray(y)
    n_features = X.shape[1]
    n_classes = int(y.max()) + 1
    client_indices: list[list[int]] = [[] for _ in range(n_clients)]
    for c in range(n_classes):
        class_mask = y == c
        class_indices = np.where(class_mask)[0]
        n_in_class = len(class_indices)
        if n_in_class == 0:
            continue
        probs = rng.dirichlet(alpha * np.ones(n_clients))
        counts = rng.multinomial(n_in_class, probs)
        start = 0
        for ci in range(n_clients):
            client_indices[ci].extend(class_indices[start:start + counts[ci]].tolist())
            start += counts[ci]
    partition: list[dict] = []
    for ci in range(n_clients):
        indices = np.array(client_indices[ci], dtype=int)
        if len(indices) == 0:
            partition.append(_make_client_empty_dict(n_features))
            continue
        shuffled = rng.permutation(len(indices))
        indices = indices[shuffled]
        n_i = len(indices)
        n_val = max(1, int(n_i * _VAL_FRACTION)) if n_i > 1 else 0
        n_test = max(1, int(n_i * _VAL_FRACTION)) if n_i > 1 else 0
        test_idx = indices[:n_test]
        val_idx = indices[n_test:n_test + n_val]
        train_idx = indices[n_test + n_val:]
        partition.append({'X_train': X[train_idx].copy(), 'y_train': y[train_idx].astype(int).copy(), 'X_val': X[val_idx].copy(), 'y_val': y[val_idx].astype(int).copy(), 'X_test': X[test_idx].copy(), 'y_test': y[test_idx].astype(int).copy()})
    return partition

def get_client_data(partition: list[dict], client_id: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Return the train/val/test arrays for the client at position client_id in the partition list. Returns a 6-tuple (X_train, y_train, X_val, y_val, X_test, y_test) with dtypes and shapes as stored in the partition. Edge cases: if client_id is out of range [-len(partition), len(partition)) raises IndexError."""
    n = len(partition)
    if client_id < -n or client_id >= n:
        raise IndexError(f'client_id {client_id} is out of range for partition of length {n}')
    client = partition[client_id]
    return (client['X_train'], client['y_train'], client['X_val'], client['y_val'], client['X_test'], client['y_test'])

def get_global_test_set(partition: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """Concatenate the test arrays of all clients in the partition to form a global test set. Returns a 2-tuple (X_test_global, y_test_global) where X_test_global is np.ndarray of shape (N_total_test, n_features) and y_test_global is np.ndarray of shape (N_total_test,), dtype int, with rows ordered by client id (client 0's test first, then client 1, etc.). Edge cases: if all clients have empty test sets returns two empty arrays of shape (0, n_features) and (0,)."""
    if not partition:
        return (np.empty((0, 0), dtype=np.float64), np.empty((0,), dtype=int))
    n_features: int = partition[0]['X_test'].shape[1]
    all_X: list[np.ndarray] = []
    all_y: list[np.ndarray] = []
    for client in partition:
        X_test: np.ndarray = client['X_test']
        y_test: np.ndarray = client['y_test']
        if len(X_test) > 0:
            all_X.append(X_test)
            all_y.append(y_test)
    if not all_X:
        return (np.empty((0, n_features), dtype=np.float64), np.empty((0,), dtype=int))
    X_test_global: np.ndarray = np.concatenate(all_X, axis=0).astype(np.float64)
    y_test_global: np.ndarray = np.concatenate(all_y, axis=0).astype(int)
    return (X_test_global, y_test_global)

def _make_client_empty_dict(n_features: int) -> dict:
    """Create a dict with empty train/val/test arrays for a client with no samples."""
    empty_x = np.empty((0, n_features), dtype=np.float64)
    empty_y = np.empty((0,), dtype=int)
    return {'X_train': empty_x.copy(), 'y_train': empty_y.copy(), 'X_val': empty_x.copy(), 'y_val': empty_y.copy(), 'X_test': empty_x.copy(), 'y_test': empty_y.copy()}
