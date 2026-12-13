"""Implements the FedAvg algorithm: per-client local training via logistic regression and server-side weighted averaging of client model parameters."""
import torch
from logistic_model import LogisticRegressionModel


def fedavg_local_train(
    X: torch.Tensor,
    y: torch.Tensor,
    client_weights: dict,
    global_weights: dict,
    lr: float,
    epochs: int,
    seed: int,
) -> dict:
    """Performs standard (non-proximal) local training on a single client's data for one FedAvg round.

    Constructs a LogisticRegressionModel, loads global_weights, trains locally,
    and returns the result dict from train_local (keys 'weights' and 'n_samples').
    client_weights is unused (present for interface symmetry with FedProx).
    """
    _ = client_weights  # unused in FedAvg; kept for interface symmetry with FedProx
    n_features: int = X.shape[1]
    n_classes: int = global_weights['weight'].shape[0]
    model = LogisticRegressionModel(n_features, n_classes)
    with torch.no_grad():
        model.model.weight = torch.nn.Parameter(global_weights['weight'].clone())
        model.model.bias = torch.nn.Parameter(global_weights['bias'].clone())
    result = model.train_local(X, y, epochs, lr, seed)
    return result


def fedavg_aggregate(
    client_weights: list,
    client_sample_counts: list,
) -> dict:
    """Aggregates locally trained client model parameters via weighted averaging.

    Each element of *client_weights* is a dict with keys ``'weight'`` and
    ``'bias'`` (torch.Tensor).  Returns a dict with keys ``'weight'`` and
    ``'bias'`` representing the averaged global parameters, or ``None``
    values when the input is empty / all counts are zero.
    """
    if not client_weights:
        return {'weight': None, 'bias': None}
    total_samples: int = sum(client_sample_counts)
    if total_samples == 0:
        return {'weight': None, 'bias': None}
    agg_weight: torch.Tensor = torch.zeros_like(client_weights[0]['weight'])
    agg_bias: torch.Tensor = torch.zeros_like(client_weights[0]['bias'])
    for w, n in zip(client_weights, client_sample_counts):
        agg_weight += n * w['weight']
        agg_bias += n * w['bias']
    agg_weight = agg_weight / total_samples
    agg_bias = agg_bias / total_samples
    return {'weight': agg_weight, 'bias': agg_bias}
