"""Generate synthetic multiclass classification data partitioned across clients using a Dirichlet non-IID distribution, sample straggler subsets, and provide per-client mini-batch iteration for local training."""
from __future__ import annotations
import numpy as np
CLIENT_DATA_KEYS: list[str] = ['X', 'y', 'n_samples']

def generate_data(num_clients: int, dirichlet_alpha: float, num_classes: int, samples_per_class: int, seed: int) -> dict:
    """Create a synthetic multiclass classification dataset and partition it across clients following a Dirichlet non-IID distribution, also reserving a global test set.

    Returns a dict with keys:
      'clients': dict mapping client index (int 0..num_clients-1) to a sub-dict with keys 'X' (numpy ndarray, shape (n_i, n_features), dtype float64), 'y' (numpy ndarray, shape (n_i,), dtype int64, values in 0..num_classes-1), 'n_samples' (int, the number of samples assigned to that client, >= 0).
      'test': dict with keys 'X' (numpy ndarray, shape (n_test, n_features), dtype float64) and 'y' (numpy ndarray, shape (n_test,), dtype int64); approximately TEST_FRACTION of total samples held out uniformly at random before the Dirichlet partition.

    Feature generation: each class c in 0..num_classes-1 draws samples_per_class points from a multivariate Gaussian centered at a class-specific mean vector (seeded deterministically so the same seed always produces the same means) with isotropic covariance; n_features is read from parameters.N_FEATURES.

    Partitioning procedure: for each class, sample a Dirichlet(dirichlet_alpha) vector of length num_clients and distribute that class's samples proportionally (using a random multinomial split). When dirichlet_alpha is very small the partition is highly skewed (one or few clients dominate a class); when large, the split is near-uniform. Some clients may receive zero samples for certain classes or even zero total samples.

    Determinism: two calls with identical arguments produce identical output. The 'seed' parameter controls both class-mean generation and the Dirichlet sampling."""
    from parameters import N_FEATURES, TEST_FRACTION
    rng = np.random.default_rng(seed)
    rng_means = np.random.default_rng(seed)
    means = rng_means.normal(loc=0.0, scale=3.0, size=(num_classes, N_FEATURES))
    all_X: list[np.ndarray] = []
    all_y: list[np.ndarray] = []
    for c in range(num_classes):
        samples = rng.normal(loc=means[c], scale=1.0, size=(samples_per_class, N_FEATURES))
        labels = np.full(samples_per_class, c, dtype=np.int64)
        all_X.append(samples)
        all_y.append(labels)
    X = np.concatenate(all_X, axis=0).astype(np.float64)
    y = np.concatenate(all_y, axis=0).astype(np.int64)
    n_total = len(X)
    n_test = int(n_total * TEST_FRACTION)
    test_indices = rng.choice(n_total, size=n_test, replace=False)
    train_indices = np.setdiff1d(np.arange(n_total), test_indices)
    test_X = X[test_indices]
    test_y = y[test_indices]
    train_X = X[train_indices]
    train_y = y[train_indices]
    perm = rng.permutation(len(train_X))
    train_X = train_X[perm]
    train_y = train_y[perm]
    clients: dict[int, dict] = {}
    for i in range(num_clients):
        clients[i] = {'X': np.empty((0, N_FEATURES), dtype=np.float64), 'y': np.empty(0, dtype=np.int64), 'n_samples': 0}
    for c in range(num_classes):
        class_mask = train_y == c
        class_X_c = train_X[class_mask]
        class_indices = np.where(class_mask)[0]
        n_c = len(class_indices)
        if n_c == 0:
            continue
        dirichlet_probs = rng.dirichlet(np.full(num_clients, dirichlet_alpha))
        counts = rng.multinomial(n_c, dirichlet_probs)
        offset = 0
        for i in range(num_clients):
            count_i = int(counts[i])
            if count_i > 0:
                sel_indices = class_indices[offset:offset + count_i]
                clients[i]['X'] = np.vstack([clients[i]['X'], class_X_c[offset:offset + count_i]])
                clients[i]['y'] = np.concatenate([clients[i]['y'], train_y[sel_indices]])
                offset += count_i
    for i in range(num_clients):
        clients[i]['n_samples'] = int(len(clients[i]['y']))
    return {'clients': clients, 'test': {'X': test_X, 'y': test_y}}

def sample_stragglers(num_clients: int, straggler_fraction: float, seed: int) -> list:
    """Select a subset of clients that are offline (stragglers) in the current round.

    Returns a list of ints (client indices, each in 0..num_clients-1, no duplicates) whose length equals int(num_clients * straggler_fraction). Indices are chosen uniformly at random without replacement.

    Edge cases:
      straggler_fraction == 0.0 returns an empty list [].
      straggler_fraction == 1.0 returns a list of all client indices 0..num_clients-1 (shuffled).

    Determinism: two calls with identical arguments return the same list. The 'seed' parameter controls random selection."""
    n_stragglers: int = int(num_clients * straggler_fraction)
    if n_stragglers == 0:
        return []
    if n_stragglers >= num_clients:
        rng = np.random.default_rng(seed)
        return rng.permutation(num_clients).tolist()
    rng = np.random.default_rng(seed)
    selected = rng.choice(num_clients, size=n_stragglers, replace=False)
    return selected.tolist()

def get_client_batches(client_data: dict, batch_size: int, epoch: int, rng: np.random.Generator) -> list:
    """Shuffle a single client's local dataset and split it into mini-batches for one epoch of local SGD.

    Parameters:
      client_data: a sub-dict of a single client with keys 'X' (numpy ndarray, 2-D), 'y' (numpy ndarray, 1-D), and optionally 'n_samples' (int). At least 'X' and 'y' must be present.
      batch_size: number of samples per batch (the last batch may be smaller if the client's data does not divide evenly).
      epoch: integer epoch index; used only for docstring-level bookkeeping and does not alter the sampling logic (shuffling is driven by 'rng').
      rng: a numpy random Generator used to shuffle sample order.

    Returns a list of tuples (X_batch, y_batch) where X_batch is a numpy ndarray of shape (min(batch_size, n_i), n_features) and y_batch is a numpy ndarray of shape (min(batch_size, n_i),). Batches cover all of the client's samples exactly once (a full epoch).

    Edge cases:
      If the client has 0 samples (empty X), returns an empty list [].
      If the client has fewer samples than batch_size, returns a single batch with all samples.

    Determinism: the same 'rng' state and arguments always produce the same batch order."""
    X: np.ndarray = client_data['X']
    y: np.ndarray = client_data['y']
    n_samples: int = len(y)
    if n_samples == 0:
        return []
    perm = rng.permutation(n_samples)
    batches: list[tuple[np.ndarray, np.ndarray]] = []
    for start in range(0, n_samples, batch_size):
        idx = perm[start:start + batch_size]
        batches.append((X[idx], y[idx]))
    return batches
