"""Implements the server-side aggregation logic for Federated Averaging (FedAvg) and Federated Prox (FedProx) on the model weight matrices."""
import numpy as np

def aggregate_weights(weights_list: list[np.ndarray], client_sizes: list[int], server_weight: np.ndarray) -> None:
    """Performs in-place weighted average aggregation (FedAvg) on server_weight.

    Updates server_weight to the weighted mean of the client weight matrices provided in weights_list, where the weights are proportional to the number of local training samples (client_sizes). The weight for each client is its local sample size divided by the total number of samples across all participating clients.

    Parameters:
        weights_list: A list of numpy arrays, each with shape (DIM_FEATURES + 1, NUM_CLASSES), containing the client parameters.
        client_sizes: A list of integers of the same length as weights_list, where each element is the number of local training samples used by the corresponding client.
        server_weight: A numpy array of shape (DIM_FEATURES + 1, NUM_CLASSES) that is updated in-place to hold the aggregated weights.

    Edge cases:
        An empty weights_list results in no change to server_weight.
        If the sum of client_sizes is zero, server_weight remains unchanged."""
    if not weights_list:
        return
    total_size = sum(client_sizes)
    if total_size == 0:
        return
    aggregated = np.zeros_like(server_weight)
    for weights, size in zip(weights_list, client_sizes):
        if size > 0:
            aggregated += size / total_size * weights
    server_weight[:] = aggregated

def apply_proximal_correction(client_weights: np.ndarray, server_weight: np.ndarray, mu: float) -> np.ndarray:
    """Applies the FedProx correction to client weights.

    Computes the proximal constraint correction for a single client, returning the updated client weights without modifying the input arrays. The update rule is w_new = w_local - (1 / (1 + mu)) * (w_local - w_global). This encourages the local model to stay close to the global model.

    Parameters:
        client_weights: The client's local model weights as a numpy array of shape (DIM_FEATURES + 1, NUM_CLASSES).
        server_weight: The current global model weights as a numpy array of shape (DIM_FEATURES + 1, NUM_CLASSES).
        mu: The hyperparameter controlling the strength of the proximal constraint (MU_FEDPROX).

    Returns:
        A new numpy array of shape (DIM_FEATURES + 1, NUM_CLASSES) containing the corrected client weights."""
    coefficient = 1.0 / (1.0 + mu)
    return client_weights - coefficient * (client_weights - server_weight)
