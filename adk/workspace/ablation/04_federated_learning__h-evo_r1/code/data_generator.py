"""Generate synthetic multiclass classification data using numpy random and partition it across clients using Dirichlet distribution to control statistical heterogeneity."""
from sklearn.model_selection import train_test_split
import numpy as np

def generate_dataset(n_samples: int, n_features: int, n_classes: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate a synthetic multiclass classification dataset with balanced classes. Each class has a random centroid drawn uniformly from [-5, 5] in n_features-dimensional space, and samples are drawn from a multivariate normal distribution centred at that class's centroid with identity covariance. Class labels are assigned cyclically (0, 1, 2, …, n_classes-1, 0, 1, …) to guarantee equal class counts, then the full (X, y) pair is split into a training set and a held-out test set with the fraction controlled by parameters.TEST_SIZE. Returns a four-element tuple (X_train, X_test, y_train, y_test) where X arrays have shape (n, n_features) and dtype float64, and y arrays have shape (n,) and dtype int64. Two calls with the same arguments and seed produce identical arrays."""
    import parameters
    rng = np.random.default_rng(seed)
    per_class = n_samples // n_classes
    centroids = rng.uniform(-5.0, 5.0, size=(n_classes, n_features))
    X_parts: list[np.ndarray] = []
    y_parts: list[np.ndarray] = []
    for c in range(n_classes):
        X_parts.append(rng.normal(centroids[c], 1.0, size=(per_class, n_features)))
        y_parts.append(np.full(per_class, c, dtype=np.int64))
    X = np.vstack(X_parts).astype(np.float64)
    y = np.concatenate(y_parts).astype(np.int64)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=parameters.TEST_SIZE, random_state=seed, stratify=y)
    return (X_train, X_test, y_train, y_test)

def partition_dirichlet(X: np.ndarray, y: np.ndarray, n_clients: int, alpha: float, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Partition the training dataset (X, y) across n_clients clients using a Dirichlet distribution to control statistical heterogeneity. For each class independently, a weight vector of length n_clients is drawn from Dirichlet(alpha / class_count, class_count), where class_count is the number of classes present in y. Each class's samples are then distributed among clients in proportion to the Dirichlet-drawn weights, so that low alpha values (e.g. 0.1) produce highly skewed, non-IID partitions (a few clients dominate each class) while high alpha values (e.g. 1.0) approximate uniform IID splits. A client that receives no samples of a given class simply has no such samples in its local dataset. Returns a list of length n_clients where each element is a tuple (X_i, y_i) with X_i of shape (n_i, n_features), y_i of shape (n_i,), and n_i may be zero (in which case both arrays are empty with the correct dtypes). Two calls with the same arguments and seed produce identical partitions."""
    rng = np.random.default_rng(seed)
    classes = np.unique(y)
    class_count = len(classes)
    alpha_per_class = alpha / class_count
    n_features = X.shape[1]
    client_indices: list[list[int]] = [[] for _ in range(n_clients)]
    for cls in classes:
        cls_indices = np.where(y == cls)[0]
        n_cls_samples = len(cls_indices)
        weights = rng.dirichlet(np.full(n_clients, alpha_per_class))
        raw_counts = weights * n_cls_samples
        floor_counts = np.floor(raw_counts).astype(int)
        remainder = n_cls_samples - floor_counts.sum()
        fractional = raw_counts - floor_counts
        extra_order = np.argsort(-fractional)
        for i in range(remainder):
            floor_counts[extra_order[i]] += 1
        perm = rng.permutation(n_cls_samples)
        start = 0
        for ci in range(n_clients):
            end = start + floor_counts[ci]
            client_indices[ci].extend(cls_indices[perm[start:end]])
            start = end
    result: list[tuple[np.ndarray, np.ndarray]] = []
    for indices in client_indices:
        idx = np.array(sorted(indices), dtype=np.int64)
        Xi = X[idx].astype(np.float64) if len(idx) > 0 else np.empty((0, n_features), dtype=np.float64)
        yi = y[idx].astype(np.int64) if len(idx) > 0 else np.empty((0,), dtype=np.int64)
        result.append((Xi, yi))
    return result
