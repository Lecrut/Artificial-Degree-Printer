"""Implement Adaptive FedProx which dynamically adjusts the proximal parameter mu based on the dispersion of client model weights relative to the global model."""
import numpy as np
from model import LogisticModel
from fedprox import FedProxTrainer

class AdaptiveFedProxTrainer:
    """Server-side Adaptive FedProx trainer that dynamically adjusts the proximal regularization parameter mu based on the mean squared dispersion of client model weights relative to the internal global model, scaled by mu_scale. The global model state is managed entirely within the instance and updated in-place each round. compute_adaptive_mu exposes the round-specific mu so the federated engine can obtain it before dispatching local training."""
    learning_rate: float
    local_epochs: int
    mu_scale: float
    global_model: LogisticModel

    def __init__(self, model_params: tuple[int, int], learning_rate: float, local_epochs: int, mu_scale: float):
        """Initialize the Adaptive FedProx trainer. model_params is a tuple (n_features, n_classes) used to construct an internal LogisticModel stored as self.global_model, which serves as the reference for proximal regularization and adaptive mu computation throughout the training loop. learning_rate is the step size for client local gradient descent. local_epochs is the number of full-batch gradient descent epochs per client per round. mu_scale is a positive float that controls the sensitivity of the adaptive proximal parameter: larger mu_scale yields stronger regularization for a given level of client weight dispersion. The internal global_model is initialized once at construction with random weights from LogisticModel.__init__. No training data is required at construction time."""
        raise NotImplementedError

    def server_round(self, client_models: list[LogisticModel], client_samples: list[int]) -> tuple[tuple[np.ndarray, np.ndarray], float]:
        """Perform one server-side aggregation round for Adaptive FedProx. Compute a weighted average of the client model weight arrays, where each client's contribution is weighted by its number of local training samples divided by the total number of samples across all clients. Update self.global_model's internal weights in-place to the aggregated values. Return a tuple of (aggregated_weights, average_loss_placeholder), where aggregated_weights is a tuple (W_agg, b_agg) with W_agg of shape (n_features, n_classes) and b_agg of shape (n_classes,), and average_loss_placeholder is 0.0 (loss is tracked by the engine externally). The client_models list must be non-empty; each element is a LogisticModel whose get_weights() returns its locally trained (W, b). The client_samples list has the same length as client_models and each element is a positive integer count of samples used in local training. If client_models is empty, raise ValueError. self.global_model is modified in-place so that subsequent calls to compute_adaptive_mu or local training use the updated weights as the proximal reference."""
        raise NotImplementedError

    def compute_adaptive_mu(self, client_models: list[LogisticModel], global_model: LogisticModel) -> float:
        """Compute an adaptive proximal regularization parameter mu from the dispersion of client model weights relative to the provided global model. For each client model, retrieve its current weights (W_c, b_c) via get_weights() and the global model's weights (W_g, b_g) via get_weights(). Compute the mean squared difference between W_c and W_g (averaged over all elements of the (n_features, n_classes) array) and the mean squared difference between b_c and b_g (averaged over all elements of the (n_classes,) array), then sum these two scalar values. Average this combined scalar across all client models to obtain the mean dispersion, then multiply by self.mu_scale to produce mu. The result is always non-negative. If client_models is empty, return 0.0. If all client weights are identical to the global model (zero dispersion), mu is 0.0. Returns a float in [0, inf) representing the adaptive proximal regularization strength for the current round."""
        raise NotImplementedError
