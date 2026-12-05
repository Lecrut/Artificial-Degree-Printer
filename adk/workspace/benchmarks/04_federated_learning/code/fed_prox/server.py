"""Server-side logic for client selection and federated model aggregation (FedProx and FedAvg) with straggler support."""
from typing import List, Tuple
import numpy as np

def select_clients(n_clients: int, threshold: float, seed: int) -> List[int]:
    """Selects a subset of client indices to participate in the current federated round based on a straggler rate. Returns a list of unique client indices (integers from 0 to n_clients-1). If a client is selected as a straggler (probability 1 - threshold), it is excluded. The selection is deterministic for a given seed. The number of selected clients is at least 1, as the threshold is constrained to be < 1.0."""
    rng = np.random.default_rng(seed)
    mask = rng.random(n_clients) < threshold
    if not mask.any():
        mask[0] = True
    return [int(i) for i in np.where(mask)[0]]

def aggregate_prox(weights_list: List[np.ndarray], weights: np.ndarray, bias_list: List[np.ndarray], bias: np.ndarray, mu: float, n_participants: int) -> Tuple[np.ndarray, np.ndarray]:
    """Performs FedProx aggregation on client updates. Takes a list of local model weight updates and biases, the global initial model parameters, a proximal coefficient mu, and the number of participants. The local updates are interpreted as the difference between the local model and the global model (local - global). The method computes the weighted average of these updates, then applies the proximal gradient step to the global parameters to prevent local drift. Returns a tuple of (new_weights, new_bias) as numpy arrays, representing the updated global model."""
    mean_w_update = np.mean(np.array(weights_list), axis=0)
    mean_b_update = np.mean(np.array(bias_list), axis=0)
    prox_w = weights + (mean_w_update - weights) / (1.0 + mu)
    prox_b = bias + (mean_b_update - bias) / (1.0 + mu)
    return (prox_w, prox_b)

def aggregate_avg(weights_list: List[np.ndarray], weights: np.ndarray, bias_list: List[np.ndarray], bias: np.ndarray, n_participants: int) -> Tuple[np.ndarray, np.ndarray]:
    """Performs standard FedAvg aggregation (weighted average) on client updates. Takes a list of local model weight updates and biases, the current global model parameters, and the number of participants. The local updates are interpreted as the difference between the local model and the global model (local - global). The method computes the mean of the local updates and adds it to the initial global parameters to obtain the new global state. Returns a tuple of (new_weights, new_bias) as numpy arrays, representing the updated global model."""
    mean_w_update = np.mean(np.array(weights_list), axis=0)
    mean_b_update = np.mean(np.array(bias_list), axis=0)
    return (weights + mean_w_update, bias + mean_b_update)
