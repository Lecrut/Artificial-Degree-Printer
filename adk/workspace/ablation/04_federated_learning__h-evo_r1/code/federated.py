"""Implement a single federated learning round with client selection, straggler simulation, local training for FedAvg and FedProx, server-side weighted aggregation, and per-round metrics collection including cross-client loss variance and per-client weight dictionaries."""
import numpy as np
from model import LogisticRegression

def select_clients(n_clients: int, fraction: float, seed: int) -> list[int]:
    """Randomly select a subset of client indices without replacement for partial participation.

    Returns a sorted list of unique int indices from range(n_clients) with length
    max(1, int(round(n_clients * fraction))). If fraction >= 1.0, returns all indices.
    """
    if fraction >= 1.0:
        return list(range(n_clients))
    k = max(1, int(round(n_clients * fraction)))
    if k >= n_clients:
        return list(range(n_clients))
    rng = np.random.default_rng(seed)
    indices = rng.choice(n_clients, size=k, replace=False)
    return sorted(indices.tolist())

def simulate_stragglers(client_datasets: list[tuple[np.ndarray, np.ndarray]], dropout_rate: float, seed: int) -> list[tuple[np.ndarray, np.ndarray] | None]:
    """Simulate client dropout by randomly dropping each client's data with probability dropout_rate.

    Returns list of same length; each entry is the original (X, y) tuple or None.
    At least one client participates: if all dropped, the first is retained.
    """
    rng = np.random.default_rng(seed)
    n = len(client_datasets)
    result: list[tuple[np.ndarray, np.ndarray] | None] = [
        None if rng.random() < dropout_rate else client_datasets[i] for i in range(n)
    ]
    if all((entry is None for entry in result)):
        result[0] = client_datasets[0]
    return result

def aggregate(client_weights: list[dict], client_sizes: list[int]) -> dict:
    """Perform server-side weighted aggregation of client model parameters.

    Computes sample-count-weighted average. Returns dict with keys 'W', 'b', 'total_samples'.
    Raises ValueError if client_weights is empty.
    """
    if not client_weights:
        raise ValueError('client_weights must not be empty')
    total = sum(client_sizes)
    if total == 0:
        w = len(client_weights)
        weights = [1.0 / w] * w
    else:
        weights = [s / total for s in client_sizes]
    w_agg = np.zeros_like(client_weights[0]['W'], dtype=float)
    b_agg = np.zeros_like(client_weights[0]['b'], dtype=float)
    for ci, weight in zip(range(len(client_weights)), weights):
        w_agg += weight * client_weights[ci]['W']
        b_agg += weight * client_weights[ci]['b']
    return {'W': w_agg, 'b': b_agg, 'total_samples': total}

def local_train_fedavg(model: LogisticRegression, data: tuple[np.ndarray, np.ndarray], n_epochs: int, batch_size: int, lr: float, seed: int) -> dict:
    """Train client model on local data using FedAvg (no proximal regularization).

    For each epoch, calls sgd_step with proximal_weight=0.0 and updates model.W/b
    from the returned values since sgd_step does not mutate the model.
    Returns dict with keys 'W', 'b', 'n_samples', 'loss'.
    """
    X, y = data
    n_samples = int(len(X))
    for epoch in range(n_epochs):
        derived_seed = seed + epoch
        result = model.sgd_step(
            X=X, y=y, learning_rate=lr,
            proximal_weight=0.0, w_global=model.W.copy(),
            batch_size=batch_size, seed=derived_seed
        )
        model.W = result['W']
        model.b = result['b']
    return {'W': model.W.copy(), 'b': model.b.copy(), 'n_samples': n_samples, 'loss': float(result['loss'])}

def local_train_fedprox(model: LogisticRegression, data: tuple[np.ndarray, np.ndarray], n_epochs: int, batch_size: int, lr: float, mu: float, w_global: np.ndarray, b_global: np.ndarray, seed: int) -> dict:
    """Train client model on local data using FedProx with proximal regularization.

    For each epoch, calls sgd_step with proximal_weight=mu toward w_global and
    updates model.W/b from the returned values. Loss is computed by constructing
    a temporary LogisticRegression with final W and b, excluding proximal penalty.
    Returns dict with keys 'W', 'b', 'n_samples', 'loss'.
    """
    X, y = data
    n_samples = int(len(X))
    for epoch in range(n_epochs):
        derived_seed = seed + epoch
        result = model.sgd_step(
            X=X, y=y, learning_rate=lr,
            proximal_weight=mu, w_global=w_global,
            batch_size=batch_size, seed=derived_seed
        )
        model.W = result['W']
        model.b = result['b']
    temp_model = LogisticRegression(w_global.shape[0], w_global.shape[1], seed=0)
    temp_model.W = model.W.copy()
    temp_model.b = model.b.copy()
    final_loss = temp_model.loss(X, y)
    return {'W': model.W.copy(), 'b': model.b.copy(), 'n_samples': n_samples, 'loss': float(final_loss)}

def federated_round(w_global: np.ndarray, b_global: np.ndarray, client_datasets: list[tuple[np.ndarray, np.ndarray]], test_data: tuple[np.ndarray, np.ndarray], method: str, mu: float, n_epochs: int, batch_size: int, lr: float, client_fraction: float, dropout_rate: float, seed: int) -> dict:
    """Execute one complete federated learning round with client selection, straggler simulation, local training, and aggregation.

    Selects clients, simulates stragglers, trains local models via the chosen method,
    aggregates results, and computes evaluation metrics including loss variance.
    Returns dict with aggregated parameters, accuracy, losses, and client weights.
    """
    n_clients = len(client_datasets)
    selected_indices = select_clients(n_clients, client_fraction, seed)
    n_selected = len(selected_indices)
    selected_datasets = [client_datasets[i] for i in selected_indices]
    straggler_seed = int(np.random.default_rng(seed).integers(0, 2 ** 31))
    surviving_datasets = simulate_stragglers(selected_datasets, dropout_rate, straggler_seed)
    participating = [(idx, data) for idx, data in zip(selected_indices, surviving_datasets) if data is not None]
    n_participating = len(participating)
    n_features = w_global.shape[0]
    n_classes = w_global.shape[1]
    if n_participating == 0:
        return {'w_global': w_global.copy(), 'b_global': b_global.copy(), 'test_accuracy': 0.0, 'client_accuracies': [], 'client_losses': [], 'loss_variance': 0.0, 'client_weights': [], 'n_participating': 0, 'n_selected': n_selected}
    X_test, y_test = test_data
    client_results: list[dict] = []
    for rank, (client_idx, (X_i, y_i)) in enumerate(participating):
        model = LogisticRegression(n_features, n_classes, seed=0)
        model.W = w_global.copy()
        model.b = b_global.copy()
        client_seed = seed + rank + 1
        if method == 'fedavg':
            result = local_train_fedavg(model, (X_i, y_i), n_epochs, batch_size, lr, client_seed)
        elif method == 'fedprox_fixed':
            result = local_train_fedprox(model, (X_i, y_i), n_epochs, batch_size, lr, mu, w_global, b_global, client_seed)
        else:
            raise ValueError(f'Unknown method: {method}')
        client_results.append(result)
    client_weights_list = [{'W': r['W'], 'b': r['b']} for r in client_results]
    client_sizes = [r['n_samples'] for r in client_results]
    aggregated = aggregate(client_weights_list, client_sizes)
    w_agg = aggregated['W']
    b_agg = aggregated['b']
    logits = X_test @ w_agg + b_agg
    predictions = np.argmax(logits, axis=1)
    test_accuracy = float(np.mean(predictions == y_test))
    client_accuracies: list[float] = []
    for result in client_results:
        logits_i = X_test @ result['W'] + result['b']
        preds_i = np.argmax(logits_i, axis=1)
        client_accuracies.append(float(np.mean(preds_i == y_test)))
    client_losses = [float(r['loss']) for r in client_results]
    loss_variance = float(np.var(client_losses, ddof=0))
    return {'w_global': w_agg, 'b_global': b_agg, 'test_accuracy': test_accuracy, 'client_accuracies': client_accuracies, 'client_losses': client_losses, 'loss_variance': loss_variance, 'client_weights': client_weights_list, 'n_participating': n_participating, 'n_selected': n_selected}