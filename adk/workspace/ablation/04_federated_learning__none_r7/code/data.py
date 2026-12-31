"""Generates non-IID synthetic multiclass classification data partitioned across clients via Dirichlet distribution and simulates client straggler dropout."""
import numpy as np
from params import N_CLIENTS, N_SAMPLES, N_CLASSES, N_FEATURES

def generate_non_iid_data(alpha: float, n_clients: int, n_samples: int, n_classes: int, n_features: int, seed: int) -> tuple[list[np.ndarray], list[np.ndarray], np.ndarray, np.ndarray]:
    """Generates synthetic multiclass classification data partitioned across clients using a Dirichlet distribution."""
    if n_clients < 1:
        raise ValueError('n_clients must be >= 1')
    if n_classes < 2:
        raise ValueError('n_classes must be >= 2')
    if n_features < 1:
        raise ValueError('n_features must be >= 1')
    if alpha <= 0:
        raise ValueError('alpha must be > 0')
    if n_samples == 0:
        return ([np.empty((0, n_features)) for _ in range(n_clients)], [np.empty((0,), dtype=int) for _ in range(n_clients)], np.empty((0, n_features)), np.empty((0,), dtype=int))
    rng = np.random.default_rng(seed)
    centroids = rng.standard_normal((n_classes, n_features)) * 3.0
    per_class = n_samples // n_classes
    samples_per_class = [per_class] * n_classes
    for c in range(n_samples - per_class * n_classes):
        samples_per_class[c] += 1
    X_parts: list[np.ndarray] = []
    y_parts: list[np.ndarray] = []
    for c in range(n_classes):
        X_c = rng.standard_normal((samples_per_class[c], n_features)) + centroids[c]
        y_c = np.full(samples_per_class[c], c, dtype=int)
        X_parts.append(X_c)
        y_parts.append(y_c)
    X_all = np.concatenate(X_parts, axis=0)
    y_all = np.concatenate(y_parts)
    class_indices: list[np.ndarray] = [np.where(y_all == c)[0] for c in range(n_classes)]
    class_pool: list[list[int]] = [list(ci) for ci in class_indices]
    for lst in class_pool:
        rng.shuffle(lst)
    raw_totals = np.ones(n_clients) * (n_samples / n_clients)
    counts_list = [int(np.floor(float(x))) for x in raw_totals]
    remainder = n_samples - sum(counts_list)
    if remainder > 0:
        fractional_parts = (raw_totals - np.array(counts_list, dtype=float)).tolist()
        client_order = sorted(range(n_clients), key=lambda i: -fractional_parts[i])
        for i in range(remainder):
            counts_list[int(client_order[i % n_clients])] += 1
    raw_dir = np.array([rng.dirichlet(np.ones(n_classes) * alpha) for _ in range(n_clients)])
    client_X: list[np.ndarray] = []
    client_y: list[np.ndarray] = []
    for k in range(n_clients):
        n_take = counts_list[k]
        if n_take == 0:
            client_X.append(np.empty((0, n_features)))
            client_y.append(np.empty((0,), dtype=int))
            continue
        desired = [0] * n_classes
        remaining = n_take
        order = list(range(n_classes))
        rng.shuffle(order)
        for c in order:
            if remaining <= 0:
                break
            avail_len = len(class_pool[c])
            if avail_len == 0:
                continue
            take_c = min(int(np.floor(float(raw_dir[k, c]) * n_take)), remaining, avail_len)
            desired[c] = take_c
            remaining -= take_c
        if remaining > 0:
            for c in order:
                if remaining <= 0:
                    break
                extra = min(remaining, len(class_pool[c]) - desired[c])
                if extra > 0:
                    desired[c] += extra
                    remaining -= extra
        client_rows: list[np.ndarray] = []
        client_labels: list[np.ndarray] = []
        for c in range(n_classes):
            if desired[c] <= 0:
                continue
            picked = class_pool[c][:desired[c]]
            del class_pool[c][:desired[c]]
            picked_indices = np.array(picked, dtype=int)
            client_rows.append(X_all[picked_indices])
            client_labels.append(y_all[picked_indices])
        if client_rows:
            client_X_arr = np.concatenate(client_rows, axis=0)
            client_y_arr = np.concatenate(client_labels, axis=0)
        else:
            client_X_arr = np.empty((0, n_features))
            client_y_arr = np.empty((0,), dtype=int)
        if len(client_y_arr) > 0:
            perm = rng.permutation(len(client_y_arr))
            client_X_arr = client_X_arr[perm]
            client_y_arr = client_y_arr[perm]
        client_X.append(client_X_arr)
        client_y.append(client_y_arr)
    test_per_class = n_samples // n_classes
    test_samples_per_class = [test_per_class] * n_classes
    for c in range(n_samples - test_per_class * n_classes):
        test_samples_per_class[c] += 1
    test_X_parts: list[np.ndarray] = []
    test_y_parts: list[np.ndarray] = []
    for c in range(n_classes):
        X_c = rng.standard_normal((test_samples_per_class[c], n_features)) + centroids[c]
        y_c = np.full(test_samples_per_class[c], c, dtype=int)
        test_X_parts.append(X_c)
        test_y_parts.append(y_c)
    test_X = np.concatenate(test_X_parts, axis=0)
    test_y = np.concatenate(test_y_parts)
    return (client_X, client_y, test_X, test_y)

def simulate_stragglers(client_indices: list[int], rate: float, seed: int) -> list[int]:
    """Randomly selects active clients after simulating a fraction of straggler dropouts.

    Parameters
    ----------
    client_indices : list[int]
        Non-empty list of client indices available in the current round.
    rate : float
        Fraction of clients that drop out, in [0.0, 1.0].
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    list[int]
        Active client indices preserving the relative order of *client_indices*.
    """
    if not client_indices:
        raise ValueError('client_indices must be non-empty')
    if rate < 0.0 or rate > 1.0:
        raise ValueError('rate must be in [0.0, 1.0]')
    if rate == 0.0:
        return list(client_indices)
    if rate == 1.0:
        return []
    rng = np.random.default_rng(seed)
    n_drop = int(round(len(client_indices) * rate))
    dropped = set(rng.choice(client_indices, size=n_drop, replace=False).tolist())
    return [c for c in client_indices if c not in dropped]
