"""Implement the FedProx algorithm with a configurable proximal regularization term that penalizes deviation from the global model during server-side aggregation."""
import numpy as np
from model import LogisticModel

class FedProxTrainer:
    """Server-side FedProx trainer that performs sample-weighted averaging of client models and maintains a global model reference for proximal regularization. The proximal penalty is applied during each client's local training via LogisticModel.local_train; this class manages the global model state and aggregation logic."""
    learning_rate: float
    local_epochs: int
    mu: float
    global_model: LogisticModel

    def __init__(self, model_params: tuple[int, int], learning_rate: float, local_epochs: int, mu: float):
        """Initialize the FedProx trainer. model_params is a tuple (n_features, n_classes) used to construct the internal LogisticModel as the global model reference. learning_rate is the step size for client local training. local_epochs is the number of full-batch gradient descent epochs per client per round. mu is the fixed proximal regularization parameter (≥ 0.0); when mu is 0.0 the trainer behaves identically to FedAvg. The internal global_model is created once at init and updated in-place each round."""
        raise NotImplementedError

    def server_round(self, client_models: list[LogisticModel], client_samples: list[int], global_model: LogisticModel) -> tuple[tuple[np.ndarray, np.ndarray], float]:
        """Perform one server-side aggregation round for FedProx. Compute a weighted average of the client model weight arrays, where each client's contribution is weighted by its number of local training samples divided by the total number of samples across all clients. Update global_model's internal weights to the aggregated values (via in-place assignment using get_weights). Return a tuple of (aggregated_weights, average_loss_placeholder), where aggregated_weights is a tuple (W_agg, b_agg) with W_agg of shape (n_features, n_classes) and b_agg of shape (n_classes,), and average_loss_placeholder is 0.0 (loss is tracked by the engine externally). The client_models list is expected to be non-empty; each element is a LogisticModel whose get_weights() returns its locally trained (W, b). The client_samples list has the same length as client_models and each element is a positive integer count of samples used in local training. If client_models is empty, raise ValueError. The global_model is modified in-place so that subsequent rounds use the updated weights as the proximal reference."""
        raise NotImplementedError
