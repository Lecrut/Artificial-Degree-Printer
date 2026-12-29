"""Implement server-side aggregation logic, per-round client straggler simulation, and global model evaluation on held-out test data for the federated learning experiment."""
import numpy as np
from parameters import TEST_FRACTION
from model import LogisticRegression
MIN_SAMPLE_WEIGHT: float = 1e-08

def aggregate_models(client_models: dict, client_data: dict) -> dict:
    """Perform weighted averaging of client model parameters (FedAvg-style server aggregation)."""
    all_client_ids = [cid for cid in client_models if cid in client_data]
    if not all_client_ids:
        raise ValueError('No clients present in both client_models and client_data.')
    total_samples = sum((float(client_data[cid]['n_samples']) for cid in all_client_ids))
    if total_samples <= 0.0:
        raise ValueError('Total sample count is zero or negative.')
    contributing = [cid for cid in all_client_ids if client_data[cid].get('n_samples', 0) >= MIN_SAMPLE_WEIGHT]
    if not contributing:
        raise ValueError('No clients contribute to aggregation.')
    ref = client_models[contributing[0]]
    w_avg = np.zeros_like(ref['W'])
    b_avg = np.zeros_like(ref['b'])
    for cid in contributing:
        weight = float(client_data[cid]['n_samples']) / total_samples
        w_avg += weight * client_models[cid]['W']
        b_avg += weight * client_models[cid]['b']
    return {'W': w_avg, 'b': b_avg}

def select_active_clients(all_clients: list, straggler_fraction: float, rng: np.random.Generator) -> list:
    """Per-round server-side simulation: select which clients participate in the current round by randomly dropping a fraction of clients. Returns a list of ints (client indices from all_clients, preserving original order) whose length equals len(all_clients) minus the number of dropped clients. The number of dropped clients is computed as int(len(all_clients) * straggler_fraction); dropped indices are chosen uniformly at random without replacement using rng, complementing the selection made by data.sample_stragglers. Edge cases: straggler_fraction == 0.0 returns all_clients as-is (a new list, not the same object); straggler_fraction >= 1.0 returns an empty list. Two calls with the same rng state and arguments return the same result."""
    if straggler_fraction >= 1.0:
        return []
    if straggler_fraction == 0.0:
        return list(all_clients)
    n = len(all_clients)
    n_drop = int(n * straggler_fraction)
    if n_drop == 0:
        return list(all_clients)
    drop_indices = set(rng.choice(n, size=n_drop, replace=False).tolist())
    return [cid for i, cid in enumerate(all_clients) if i not in drop_indices]

def evaluate_global(global_model: LogisticRegression, test_data: dict) -> dict:
    """Evaluate the current global model on the held-out test set.

    Returns a dict with 'accuracy' (float in [0, 1]) and 'loss' (float >= 0).
    Returns {'accuracy': 0.0, 'loss': float('inf')} if test data is empty.
    """
    X = test_data['X']
    y = test_data['y']
    if X.shape[0] == 0:
        return {'accuracy': 0.0, 'loss': float('inf')}
    accuracy = global_model.accuracy(X, y)
    loss = global_model.loss(X, y)
    return {'accuracy': float(accuracy), 'loss': float(loss)}
