"""Implement the FedAvg algorithm: server-side weighted averaging of client models after parallel local training."""
import numpy as np
from model import LogisticModel

class FedAvgTrainer:
    """Server-side trainer implementing the FedAvg aggregation rule: each client's (W, b) is averaged across active clients, weighted by the number of local training samples each client holds."""
    n_features: int
    n_classes: int
    learning_rate: float
    local_epochs: int

    def __init__(self, model_params: tuple[int, int], learning_rate: float, local_epochs: int):
        """Store model_params unpacked into self.n_features (model_params[0]) and self.n_classes (model_params[1]), along with self.learning_rate and self.local_epochs as public attributes. No LogisticModel is created at init time; the trainer is stateless regarding model weights and relies entirely on client-provided models during server_round. These parameters are retained for reference and potential re-initialization if needed by the caller. The model_params argument is a tuple[int, int] representing (n_features, n_classes), enabling uniform instantiation across FedAvgTrainer, FedProxTrainer, and AdaptiveFedProxTrainer by the federated engine."""
        raise NotImplementedError

    def server_round(self, client_models: list[LogisticModel], client_samples: list[int]) -> tuple[np.ndarray, np.ndarray]:
        """Aggregate the weights of all active clients via sample-count-weighted averaging and return the new global model parameters as (W, b). client_models[i] is the LogisticModel of the i-th active client after its local training in the current round; client_samples[i] is the number of local training samples held by that client. Weights are computed as W_global = sum(n_i * W_i) / sum(n_i) and b_global = sum(n_i * b_i) / sum(n_i), where n_i = client_samples[i]. Both W_global and b_global are newly allocated numpy arrays (not views into any client's internal arrays). If client_models is empty, raises ValueError. If all client_samples are zero, falls back to uniform (unweighted) averaging over len(client_models) clients. The caller is responsible for running local training on each client model before calling this method. This signature is compatible with FedProxTrainer and AdaptiveFedProxTrainer so that federated_engine can invoke server_round uniformly across all three trainers without conditional branching."""
        raise NotImplementedError
