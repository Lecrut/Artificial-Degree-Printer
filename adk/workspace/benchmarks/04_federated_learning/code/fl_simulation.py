"""Orchestrates federated learning rounds, coordinating client training, straggler simulation, and server-side aggregation for FedAvg and FedProx."""
import numpy as np
from model import LogisticRegression
from aggregation import aggregate_weights, apply_proximal_correction
NUM_FEATURES: int = 4
NUM_CLASSES: int = 3

def _serialize(model: LogisticRegression) -> np.ndarray:
    """Converts a LogisticRegression model into a single weight matrix.

    Appends the bias vector as the last row to the weight matrix, producing a
    tensor of shape (dim_features + 1, num_classes).

    Args:
        model: The LogisticRegression instance to serialize.

    Returns:
        A numpy array of shape (dim_features + 1, num_classes) containing the
        serialized parameters.
    """
    return np.vstack([model.weights, model.bias.reshape(1, -1)])

def _deserialize(params: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Reconstructs weights and bias from a serialized parameter matrix.

    The last row is extracted as the bias, and the remaining rows form the
    weights.

    Args:
        params: A numpy array of shape (dim_features + 1, num_classes).

    Returns:
        A tuple of (weights, bias), where weights has shape (dim_features,
        num_classes) and bias has shape (num_classes,).
    """
    weights = params[:-1, :]
    bias = params[-1, :]
    return (weights, bias)

def run_federated_rounds(data: dict[str, tuple[list[np.ndarray], list[np.ndarray]]], method: str, rounds: int, local_epochs: int, lr: float, mu: float, straggler_rate: float, seed: int) -> dict[str, object]:
    """Runs the specified number of federated learning rounds using either 'FedAvg' or 'FedProx'. Initializes a global server model, then simulates each round by sampling a subset of clients (excluding stragglers), performing local training for local_epochs, applying method-specific aggregation, and updating the global model. The LogisticRegression model's separate 'weights' and 'bias' are serialized into a single matrix of shape (DIM_FEATURES + 1, NUM_CLASSES) by appending the bias as the last row for all aggregation and transmission steps, and deserialized back by taking the last row as bias and the remaining rows as weights. Returns a dictionary with two keys: 'model' containing the final LogisticRegression instance representing the global server model, and 'history' containing a list of weight matrices (each shape (DIM_FEATURES + 1, NUM_CLASSES)) corresponding to the global model state at the end of each round."""
    rng = np.random.default_rng(seed)
    if not data:
        raise ValueError('Data dictionary must not be empty.')
    dim_features: int = 0
    found_features = False
    max_label_val = -1
    found_label = False
    for _, (X_list, y_list) in data.items():
        if not found_features and len(X_list) > 0:
            if X_list[0].ndim > 1:
                dim_features = X_list[0].shape[1]
            else:
                dim_features = X_list[0].size
            found_features = True
        if len(y_list) > 0:
            y_flat = np.concatenate([y.reshape(-1) for y in y_list])
            current_max = np.max(y_flat)
            if current_max > max_label_val:
                max_label_val = current_max
            found_label = True
    if not found_features:
        raise ValueError('Could not determine feature dimensions from data.')
    if not found_label:
        num_classes = NUM_CLASSES
    else:
        num_classes = int(max_label_val) + 1
    server_model = LogisticRegression(dim_features, num_classes, lr)
    server_params = _serialize(server_model)
    history: list[np.ndarray] = []
    for _ in range(rounds):
        client_ids = list(data.keys())
        num_clients = len(client_ids)
        mask = rng.random(num_clients) < 1.0 - straggler_rate
        participating_indices = np.where(mask)[0]
        if len(participating_indices) == 0:
            history.append(server_params.copy())
            continue
        client_weights_list: list[np.ndarray] = []
        client_sizes: list[int] = []
        for idx in participating_indices:
            cid = client_ids[idx]
            cX, cy = data[cid]
            n_samples = len(cX)
            client_sizes.append(n_samples)
            w, b = _deserialize(server_params)
            client_model = LogisticRegression(dim_features, num_classes, lr)
            client_model.weights = w.copy()
            client_model.bias = b.copy()
            if n_samples > 0:
                for _epoch in range(local_epochs):
                    client_model.train_step(cX, cy, lr)
            c_params = _serialize(client_model)
            client_weights_list.append(c_params)
        if method == 'FedAvg':
            aggregate_weights(client_weights_list, client_sizes, server_params)
        elif method == 'FedProx':
            corrected_weights_list: list[np.ndarray] = []
            for cw in client_weights_list:
                corrected = apply_proximal_correction(cw, server_params, mu)
                corrected_weights_list.append(corrected)
            aggregate_weights(corrected_weights_list, client_sizes, server_params)
        else:
            raise ValueError(f'Unknown method: {method}')
        history.append(server_params.copy())
    return {'model': server_model, 'history': history}
