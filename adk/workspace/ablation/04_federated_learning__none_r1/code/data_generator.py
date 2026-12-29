"""Creates synthetic multinomial logistic-regression data (features, labels) and partitions it across clients using a Dirichlet(alpha) distribution to control non-IID heterogeneity."""
import numpy as np
import numpy.typing as npt

def generate_dataset(n_samples: int, n_features: int, n_classes: int, seed: int) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.int32]]:
    """Generates a synthetic dataset for multinomial logistic regression.

    For each of n_classes classes a random weight vector of length n_features is drawn
    from a standard normal distribution. Feature vectors of shape (n_features,) are drawn
    from a multivariate normal centred at the weight vector of their assigned class, and
    labels are assigned cyclically so that each class gets approximately n_samples // n_classes
    samples. Returns a tuple (data, labels) where data is a float64 array of shape
    (n_samples, n_features) and labels is an int32 array of shape (n_samples,) with values
    in [0, n_classes). The same seed produces the identical dataset. If n_samples is not
    evenly divisible by n_classes, the first (n_samples % n_classes) classes receive one
    extra sample.
    """
    rng = np.random.default_rng(seed)
    class_centres: npt.NDArray[np.float64] = rng.standard_normal((n_classes, n_features))
    base_count: int = n_samples // n_classes
    remainder: int = n_samples % n_classes
    counts: list[int] = [base_count + (1 if c < remainder else 0) for c in range(n_classes)]
    labels_list: list[int] = []
    for c in range(n_classes):
        labels_list.extend([c] * counts[c])
    labels: npt.NDArray[np.int32] = np.array(labels_list, dtype=np.int32)
    data: npt.NDArray[np.float64] = np.empty((n_samples, n_features), dtype=np.float64)
    for i in range(n_samples):
        data[i] = class_centres[labels[i]] + rng.standard_normal(n_features)
    return (data, labels)

def partition_noniid(data: npt.NDArray[np.float64], labels: npt.NDArray[np.int32], n_clients: int, alpha: float, seed: int) -> list[tuple[npt.NDArray[np.float64], npt.NDArray[np.int32]]]:
    """Partitions the dataset across n_clients using a Dirichlet(alpha) distribution to control non-IID heterogeneity. First, indices are shuffled with the given seed. Then, for each class, the class's indices are split into n_clients groups by drawing proportions from Dirichlet(vector_of_ones(n_clients) * alpha); the Dirichlet concentration parameter alpha controls the degree of heterogeneity: small alpha (e.g. 0.1) produces highly skewed partitions where some clients hold almost all samples of a class, while large alpha (e.g. 10.0) produces near-uniform partitions. Each client receives a tuple (X, y) where X is a float64 array of shape (n_i, n_features) and y is an int32 array of shape (n_i,) containing the original labels for that client's subset. The returned list has exactly n_clients entries (in client-index order); a client may receive zero samples if the Dirichlet draw assigns it a near-zero proportion for all its classes. The same seed produces the identical partition. If data is empty or labels is empty, returns a list of n_clients empty arrays."""
    n_samples: int = data.shape[0]
    n_features: int = data.shape[1]
    if n_samples == 0:
        return [(np.empty((0, n_features), dtype=np.float64), np.empty((0,), dtype=np.int32)) for _ in range(n_clients)]
    rng = np.random.default_rng(seed)
    shuffled_indices: npt.NDArray[np.int64] = rng.permutation(n_samples)
    unique_classes: npt.NDArray[np.int32] = np.unique(labels[shuffled_indices])
    client_indices: list[npt.NDArray[np.int64]] = [np.empty(0, dtype=np.int64) for _ in range(n_clients)]
    for cls in unique_classes:
        class_mask: npt.NDArray[np.bool_] = labels[shuffled_indices] == cls
        class_indices: npt.NDArray[np.int64] = shuffled_indices[class_mask]
        n_class: int = len(class_indices)
        if n_class == 0:
            continue
        proportions: npt.NDArray[np.float64] = rng.dirichlet(np.ones(n_clients) * alpha)
        counts: npt.NDArray[np.int64] = np.floor(proportions * n_class).astype(np.int64)
        remainder: int = n_class - int(counts.sum())
        fractional_parts: npt.NDArray[np.float64] = proportions * n_class - counts
        extra_order: npt.NDArray[np.int64] = np.argsort(-fractional_parts)
        for i in range(remainder):
            counts[extra_order[i]] += 1
        offset: int = 0
        for k in range(n_clients):
            n_k: int = int(counts[k])
            if n_k > 0:
                client_indices[k] = np.concatenate([client_indices[k], class_indices[offset:offset + n_k]])
                offset += n_k
    result: list[tuple[npt.NDArray[np.float64], npt.NDArray[np.int32]]] = []
    for indices in client_indices:
        if len(indices) == 0:
            result.append((np.empty((0, n_features), dtype=np.float64), np.empty((0,), dtype=np.int32)))
        else:
            result.append((data[indices].astype(np.float64), labels[indices].astype(np.int32)))
    return result
