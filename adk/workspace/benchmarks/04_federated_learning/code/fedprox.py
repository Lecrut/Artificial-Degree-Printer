"""Implements the FedProx algorithm: local training with a proximal regularization term penalizing deviation from global weights, and weighted aggregation of client-updated parameters."""
import torch
from logistic_model import LogisticRegressionModel

def fedprox_local_train(X: torch.Tensor, y: torch.Tensor, client_weights: dict, global_weights: dict, mu: float, lr: float, epochs: int, seed: int) -> dict:
    """Performs local training on a single client using the FedProx objective. X is a torch.Tensor of shape [n_local, n_features] containing the client's local feature data. y is a torch.Tensor of shape [n_local,] containing the corresponding labels. client_weights is a dict mapping parameter names (e.g. 'weight', 'bias') to torch.Tensor values representing the current local model state; these are loaded into a working LogisticRegressionModel before training begins. global_weights is the server model dict with the same parameter keys and tensor shapes, used as the anchor for the proximal penalty term (mu/2)*||w - w_global||^2 added to the cross-entropy loss. mu is the non-negative proximal regularization coefficient (mu=0.0 reduces to standard local training without proximal term). lr is the learning rate for the local optimizer (SGD). epochs is the number of full passes over the local data. seed sets torch RNG for reproducibility: two calls with identical arguments (including the same client_weights, global_weights, mu, lr, epochs, and seed) produce identical returned weights. Returns a dict with keys: 'weights' (dict mapping parameter names such as 'weight' and 'bias' to their corresponding updated torch.Tensor values after local training) and 'n_samples' (int equal to X.shape[0]). If X is empty (shape[0] == 0), returns {'weights': client_weights copy, 'n_samples': 0} without modifying weights."""
    torch.manual_seed(seed)
    result_weights: dict = {k: v.detach().clone() for k, v in client_weights.items()}
    if X.shape[0] == 0:
        return {'weights': result_weights, 'n_samples': 0}
    n_features: int = X.shape[1]
    n_classes: int = int(y.max().item()) + 1
    model: LogisticRegressionModel = LogisticRegressionModel(n_features, n_classes)
    with torch.no_grad():
        for name, param in model.model.named_parameters():
            if name in client_weights:
                param.copy_(client_weights[name])
    for name, param in model.model.named_parameters():
        if name in result_weights:
            result_weights[name].copy_(param.detach())
    criterion = torch.nn.CrossEntropyLoss()
    for _epoch in range(epochs):
        for param in model.model.parameters():
            param.grad = None
        loss: torch.Tensor = criterion(model.model(X), y)
        if mu > 0.0:
            prox_term: torch.Tensor = torch.tensor(0.0, requires_grad=True)
            for name, param in model.model.named_parameters():
                if name in global_weights:
                    prox_term = prox_term + torch.sum((param - global_weights[name]) ** 2)
            loss = loss + mu / 2.0 * prox_term
        loss.backward()
        with torch.no_grad():
            for param in model.model.parameters():
                if param.grad is not None:
                    param -= lr * param.grad
    with torch.no_grad():
        for name, param in model.model.named_parameters():
            if name in result_weights:
                result_weights[name].copy_(param.detach())
    return {'weights': result_weights, 'n_samples': X.shape[0]}

def fedprox_aggregate(client_weights: list, client_sample_counts: list) -> dict:
    """Aggregates client-updated weight dicts into a single global weight dict via weighted averaging, where each client's contribution is weighted by its sample count divided by the total number of samples. client_weights is a list of dicts, each mapping parameter names (e.g. 'weight', 'bias') to torch.Tensor values of matching shape across all clients. client_sample_counts is a list of ints of the same length as client_weights, giving the number of local samples each client contributed. Returns a dict with the same parameter keys as the client weight dicts, where each value is the weighted average tensor: sum_i (n_i / N) * w_i, where n_i is client_sample_counts[i], N = sum(client_sample_counts), and w_i is client_weights[i][key]. If client_weights is empty, returns an empty dict. If all client_sample_counts are zero, returns the unweighted average (uniform weights 1/K for each of K clients). If client_weights and client_sample_counts have different lengths, raises ValueError. Each inner dict in client_weights must have the same set of parameter keys."""
    if len(client_weights) != len(client_sample_counts):
        raise ValueError('client_weights and client_sample_counts must have the same length.')
    if len(client_weights) == 0:
        return {}
    param_keys = client_weights[0].keys()
    total_samples = sum(client_sample_counts)
    aggregated: dict = {}
    with torch.no_grad():
        for key in param_keys:
            if total_samples > 0:
                weighted_sum = torch.zeros_like(client_weights[0][key], dtype=torch.float)
                for i in range(len(client_weights)):
                    weight = client_sample_counts[i] / total_samples
                    weighted_sum += weight * client_weights[i][key]
                aggregated[key] = weighted_sum
            else:
                uniform = torch.zeros_like(client_weights[0][key], dtype=torch.float)
                k = len(client_weights)
                for i in range(k):
                    uniform += client_weights[i][key] / k
                aggregated[key] = uniform
    return aggregated
