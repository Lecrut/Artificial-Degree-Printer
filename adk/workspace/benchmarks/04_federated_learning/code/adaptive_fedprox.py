"""Implements AdaptiveFedProx: adapts the proximal parameter mu per client based on the dispersion of client gradient updates relative to the global model, using a two-phase approach where phase 1 measures dispersion and phase 2 re-trains with the adaptive mu."""
from parameters import MU_ADAPTIVE
import torch
from logistic_model import LogisticRegressionModel
from fedprox import fedprox_aggregate, fedprox_local_train

def compute_adaptive_mu(client_gradients: list, global_weights: dict, beta: float) -> float:
    """Computes an adaptive proximal regularization coefficient mu based on the dispersion of client gradient (or deviation) vectors relative to the global model weights. client_gradients is a list of dicts, each mapping parameter names (e.g. 'weight', 'bias') to torch.Tensor values representing deviation or gradient vectors from individual clients. global_weights is a dict mapping parameter names to torch.Tensor values of the current global model. beta is a non-negative scalar controlling sensitivity: higher beta yields larger mu when dispersion is high. Returns a float mu >= 0.0, computed as beta multiplied by the mean L2 norm of client deviation vectors, i.e. beta * mean_i(||g_i||_2) where g_i is the flattened deviation tensor from client i (concatenated across all parameter keys). If client_gradients is empty, returns 0.0. If all client deviation tensors are zero (no dispersion), returns 0.0. The returned mu is suitable for use as the mu argument in fedprox_local_train."""
    if not client_gradients:
        return 0.0
    norms: list[torch.Tensor] = []
    for grad_dict in client_gradients:
        flat_parts = [p.flatten() for p in grad_dict.values()]
        if not flat_parts:
            continue
        concatenated = torch.cat(flat_parts)
        norms.append(torch.norm(concatenated, p=2))
    if not norms:
        return 0.0
    mean_norm = torch.stack(norms).mean().item()
    if mean_norm == 0.0:
        return 0.0
    return beta * mean_norm

def adaptive_fedprox_local_train(X: torch.Tensor, y: torch.Tensor, client_weights: dict, global_weights: dict, beta: float, lr: float, epochs: int, seed: int) -> dict:
    """Performs local training on a single client using a two-phase approach that adaptively computes the proximal regularization coefficient mu from the client's post-training deviation from the global model.

    Phase 1 measures dispersion by training without proximal term and computing deviation.
    Phase 2 re-trains with fedprox_local_train using the adaptive mu (MU_ADAPTIVE * beta-adjusted norm).
    """
    if X.shape[0] == 0:
        return {'weights': {k: v.clone() for k, v in client_weights.items()}, 'n_samples': 0}
    n_features = X.shape[1]
    n_classes = client_weights['weight'].shape[0]
    temp_model = LogisticRegressionModel(n_features, n_classes)
    with torch.no_grad():
        for name, param in temp_model.model.named_parameters():
            if name in client_weights:
                param.copy_(client_weights[name])
    initial_params = {k: v.clone() for k, v in client_weights.items()}
    temp_model.train_local(X, y, epochs, lr, seed)
    trained_params: dict = {}
    for name, param in temp_model.model.named_parameters():
        trained_params[name] = param.detach().clone()
    deviation_dict = {key: trained_params[key] - initial_params[key] for key in initial_params}
    mu = MU_ADAPTIVE * compute_adaptive_mu([deviation_dict], global_weights, beta)
    result = fedprox_local_train(X, y, client_weights, global_weights, mu, lr, epochs, seed)
    return result

def adaptive_fedprox_aggregate(client_weights: list, client_sample_counts: list) -> dict:
    """Aggregates client-updated weight dicts into a single global weight dict via weighted averaging, using the same aggregation logic as FedProx. client_weights is a list of dicts, each mapping parameter names (e.g. 'weight', 'bias') to torch.Tensor values of matching shape across all clients. client_sample_counts is a list of ints of the same length as client_weights, giving the number of local samples each client contributed. Returns a dict with the same parameter keys as the client weight dicts, where each value is the weighted average tensor: sum_i (n_i / N) * w_i, where n_i is client_sample_counts[i], N = sum(client_sample_counts), and w_i is client_weights[i][key]. If client_weights is empty, returns an empty dict. If all client_sample_counts are zero, returns the unweighted average (uniform weights 1/K for each of K clients). If client_weights and client_sample_counts have different lengths, raises ValueError. This is a direct delegation to fedprox_aggregate."""
    return fedprox_aggregate(client_weights, client_sample_counts)
