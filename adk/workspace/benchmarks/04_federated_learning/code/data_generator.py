"""Generates synthetic multiclass classification data and partitions it across clients using a Dirichlet distribution to control the degree of statistical heterogeneity."""
import numpy as np

def generate_clients(n_clients: int, n_features: int, n_classes: int, alpha: float, n_samples: int, seed: int) -> list:
    """Generates synthetic multiclass classification data partitioned across clients via Dirichlet distribution.

    Args:
        n_clients: Number of clients.
        n_features: Feature dimensionality.
        n_classes: Number of classes.
        alpha: Dirichlet concentration parameter.
        n_samples: Total number of samples.
        seed: Random seed for reproducibility.

    Returns:
        List of dicts with 'X' and 'y' keys per client.

    Raises:
        ValueError: If parameters are invalid.
    """
    if n_clients < 1:
        raise ValueError('n_clients must be >= 1')
    if n_classes < 2:
        raise ValueError('n_classes must be >= 2')
    if n_features < 1:
        raise ValueError('n_features must be >= 1')
    if n_samples < n_classes:
        raise ValueError('n_samples must be >= n_classes')
    if alpha <= 0:
        raise ValueError('alpha must be > 0')

    rng = np.random.default_rng(seed)
    true_W = rng.standard_normal((n_features, n_classes))
    X_global = rng.standard_normal((n_samples, n_features))
    logits = X_global @ true_W
    y_global = np.argmax(logits, axis=1).astype(np.int64)

    client_indices: list[list[int]] = [[] for _ in range(n_clients)]
    used = [False] * n_samples

    for c in range(n_classes):
        class_indices = np.where(y_global == c)[0]
        n_class_samples = len(class_indices)
        if n_class_samples == 0:
            continue
        proportions = rng.dirichlet(np.ones(n_clients) * alpha)
        raw_counts = (proportions * n_class_samples).astype(int)
        remainder = n_class_samples - int(raw_counts.sum())
        if remainder > 0:
            order = np.argsort(-proportions)
            for i in range(remainder):
                raw_counts[order[i % n_clients]] += 1
        elif remainder < 0:
            order = np.argsort(-proportions)
            for i in range(-remainder):
                if raw_counts[order[i % n_clients]] > 0:
                    raw_counts[order[i % n_clients]] -= 1
        idx_start = 0
        for i in range(n_clients):
            n_for_client = raw_counts[i]
            for idx in class_indices[idx_start:idx_start + n_for_client]:
                client_indices[i].append(int(idx))
                used[int(idx)] = True
            idx_start += n_for_client

    unassigned = [int(i) for i in range(n_samples) if not used[i]]
    unassigned_pool = list(unassigned)
    for i in range(n_clients):
        if len(client_indices[i]) == 0 and unassigned_pool:
            client_indices[i].append(unassigned_pool.pop(0))

    result: list[dict[str, np.ndarray]] = []
    for indices in client_indices:
        idx_array = np.array(indices, dtype=int)
        result.append({'X': X_global[idx_array].astype(np.float64), 'y': y_global[idx_array].astype(np.int64)})

    return result
