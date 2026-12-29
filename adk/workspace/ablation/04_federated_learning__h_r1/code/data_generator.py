"""Generate synthetic multiclass classification data via sklearn.make_classification and partition it among clients using a Dirichlet distribution to control non-IID severity."""
import numpy as np
from sklearn.datasets import make_classification

def generate_dataset(n_samples: int, n_features: int, n_classes: int, seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Generate a synthetic multiclass dataset using sklearn.datasets.make_classification.

    Returns a four-element tuple (X_train, y_train, X_test, y_test) where
    X_train has shape (n_samples, n_features) with dtype float64, y_train has
    shape (n_samples,) with integer class labels in [0, n_classes), X_test has
    shape (n_test, n_features) with dtype float64 (n_test is drawn from
    parameters.N_TEST_SAMPLES), and y_test has shape (n_test,) with integer
    class labels in [0, n_classes).  The random_state is set to seed so that
    two calls with the same seed and identical arguments produce exactly the
    same arrays.  If n_samples is too small for make_classification to satisfy
    its internal constraints, the function retries with a reduced number of
    informative features before raising.  The test set is disjoint from the
    training set (generated via a single call to make_classification followed
    by an index split).
    """
    from sklearn.model_selection import train_test_split
    from parameters import N_TEST_SAMPLES
    effective_n_classes = max(n_classes, 2)
    n_informative_options = [n_features, n_features - 1, n_features // 2 + 1]
    n_informative_options = [max(2, min(ni, n_features)) for ni in n_informative_options if ni >= 2]
    if not n_informative_options:
        n_informative_options = [2]
    total_samples = n_samples + N_TEST_SAMPLES
    last_exc: Exception | None = None
    for n_informative in n_informative_options:
        try:
            X_full, y_full = make_classification(n_samples=total_samples, n_features=n_features, n_informative=n_informative, n_classes=effective_n_classes, random_state=seed)
            indices = np.arange(total_samples)
            idx_train, idx_test = train_test_split(indices, test_size=N_TEST_SAMPLES, random_state=seed)
            X_train = X_full[idx_train].astype(np.float64)
            y_train = y_full[idx_train].astype(np.int32)
            X_test = X_full[idx_test].astype(np.float64)
            y_test = y_full[idx_test].astype(np.int32)
            return (X_train, y_train, X_test, y_test)
        except Exception as exc:
            last_exc = exc
    raise ValueError(f'Cannot generate dataset with n_samples={n_samples}, n_features={n_features}, n_classes={n_classes}') from last_exc

def dirichlet_partition(X: np.ndarray, y: np.ndarray, n_clients: int, alpha: float, seed: int) -> list[tuple[np.ndarray, np.ndarray]]:
    """Partition the dataset (X, y) among n_clients clients using a Dirichlet distribution over class labels to control non-IID severity. Returns a list of length n_clients where each element is a tuple (X_client, y_client): the feature subset and corresponding label subset assigned to that client. X_client has shape (n_k, n_features) with dtype float64 and y_client has shape (n_k,) with integer labels; n_k may vary across clients. The partitioning algorithm draws a Dirichlet proportion vector of length equal to the number of unique classes in y with concentration parameter alpha (smaller alpha yields more heterogeneous, label-skewed partitions; larger alpha yields more IID-like uniform splits). Samples of each class are then distributed among clients according to the drawn proportions. Every sample appears in exactly one client partition (no overlap, no omission). A client may receive zero samples if alpha is extremely small and random draws concentrate mass; in that case the returned tuple for that client has arrays of shape (0, n_features) and (0,). The internal numpy random Generator is seeded with the given seed, so two calls with identical arguments return identical partitions. If y contains fewer samples than n_clients, some clients will necessarily receive very few samples."""
    rng = np.random.default_rng(seed)
    n_features = X.shape[1]
    unique_classes = np.unique(y)
    n_classes = len(unique_classes)
    partitions: list[tuple[np.ndarray, np.ndarray]] = [(np.empty((0, n_features), dtype=np.float64), np.empty(0, dtype=np.int32)) for _ in range(n_clients)]
    for cls in unique_classes:
        class_indices = np.where(y == cls)[0]
        n_class_samples = len(class_indices)
        proportions = rng.dirichlet(np.full(n_clients, alpha))
        raw_counts = np.floor(proportions * n_class_samples).astype(np.int64)
        remaining = n_class_samples - int(raw_counts.sum())
        if remaining > 0:
            remainders = proportions * n_class_samples - raw_counts
            top_indices = np.argsort(remainders)[-remaining:]
            raw_counts[top_indices] += 1
        elif remaining < 0:
            excess = -remaining
            remove_order = np.argsort(raw_counts)[::-1]
            for ci in remove_order:
                if excess <= 0:
                    break
                can_remove = min(raw_counts[ci], excess)
                raw_counts[ci] -= can_remove
                excess -= can_remove
        offset = 0
        for client_id in range(n_clients):
            count = int(raw_counts[client_id])
            if count > 0:
                selected = class_indices[offset:offset + count]
                partitions[client_id] = (X[selected].astype(np.float64), y[selected].astype(np.int32))
                offset += count
    return partitions
