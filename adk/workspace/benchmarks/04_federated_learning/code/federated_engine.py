"""Orchestrates the full federated learning simulation: data partitioning, client dropout, method-specific local training, server aggregation, and per-round metric logging."""
import math
import numpy as np
import torch
from parameters import N_CLIENTS, N_ROUNDS, N_SAMPLES, N_FEATURES, N_CLASSES, LEARNING_RATE, LOCAL_EPOCHS, TARGET_ACCURACY, TEST_FRACTION, MU_ADAPTIVE_BETA
from data_generation import generate_dataset, partition_dirichlet
from logistic_model import LogisticRegressionModel
from fedavg import fedavg_local_train, fedavg_aggregate
from fedprox import fedprox_local_train, fedprox_aggregate
from adaptive_fedprox import adaptive_fedprox_local_train, adaptive_fedprox_aggregate, compute_adaptive_mu

def run_federated_experiment(method: str, alpha: float, straggler_rate: float, seed: int, mu: float | None=None) -> dict:
    """Runs a single federated learning experiment and returns convergence and performance results."""
    valid_methods = {'fedavg', 'fedprox', 'adaptive_fedprox'}
    if method not in valid_methods:
        raise ValueError(f'Unknown method: {method}. Must be one of {valid_methods}.')
    if method == 'fedprox' and mu is None:
        raise ValueError("method='fedprox' requires a non-None mu value.")
    X_train, y_train, X_test, y_test = generate_dataset(N_SAMPLES, N_FEATURES, N_CLASSES, seed)
    client_data = partition_dirichlet(X_train, y_train, N_CLIENTS, alpha, seed)
    init_model = LogisticRegressionModel(N_FEATURES, N_CLASSES)
    assert init_model.model.weight.shape == (N_CLASSES, N_FEATURES), f'Initial weight shape {init_model.model.weight.shape} != expected ({N_CLASSES}, {N_FEATURES})'
    global_weights: dict[str, torch.Tensor] = {'weight': init_model.model.weight.detach().clone(), 'bias': init_model.model.bias.detach().clone()}
    X_test_tensor = torch.from_numpy(X_test).float()
    y_test_tensor = torch.from_numpy(y_test).long()
    round_accuracies: list[float] = []
    rounds_to_target: int | None = None
    n_drop = int(straggler_rate * N_CLIENTS)
    for round_idx in range(N_ROUNDS):
        rng = torch.Generator()
        rng.manual_seed(seed * 1000 + round_idx)
        all_indices = torch.randperm(N_CLIENTS, generator=rng).tolist()
        stragglers = set(all_indices[:n_drop])
        active_clients = [i for i in range(N_CLIENTS) if i not in stragglers]
        client_weights_list: list[dict] = []
        client_sample_counts: list[int] = []
        for i in active_clients:
            client_X, client_y = client_data[i]
            client_X_tensor = torch.from_numpy(client_X).float()
            client_y_tensor = torch.from_numpy(client_y).long()
            if method == 'fedavg':
                result = fedavg_local_train(X=client_X_tensor, y=client_y_tensor, client_weights=global_weights, global_weights=global_weights, lr=LEARNING_RATE, epochs=LOCAL_EPOCHS, seed=seed * 1000 + round_idx * 100 + i)
            elif method == 'fedprox':
                current_mu: float = mu if mu is not None else 0.0
                result = fedprox_local_train(X=client_X_tensor, y=client_y_tensor, client_weights=global_weights, global_weights=global_weights, mu=current_mu, lr=LEARNING_RATE, epochs=LOCAL_EPOCHS, seed=seed * 1000 + round_idx * 100 + i)
            else:
                result = adaptive_fedprox_local_train(X=client_X_tensor, y=client_y_tensor, client_weights=global_weights, global_weights=global_weights, beta=MU_ADAPTIVE_BETA, lr=LEARNING_RATE, epochs=LOCAL_EPOCHS, seed=seed * 1000 + round_idx * 100 + i)
            client_weights_list.append(result['weights'])
            client_sample_counts.append(result['n_samples'])
        if method == 'fedavg':
            new_global_weights = fedavg_aggregate(client_weights_list, client_sample_counts)
        elif method == 'fedprox':
            new_global_weights = fedprox_aggregate(client_weights_list, client_sample_counts)
        else:
            new_global_weights = adaptive_fedprox_aggregate(client_weights_list, client_sample_counts)
        _expected_keys = {'weight', 'bias'}
        if isinstance(new_global_weights, dict) and _expected_keys.issubset(new_global_weights.keys()) and all((isinstance(new_global_weights[k], torch.Tensor) for k in _expected_keys)):
            global_weights = new_global_weights
        eval_model = LogisticRegressionModel(N_FEATURES, N_CLASSES)
        for name, param in eval_model.model.named_parameters():
            if name in global_weights:
                param.data.copy_(global_weights[name])
        accuracy = eval_model.evaluate(X_test_tensor, y_test_tensor)
        round_accuracies.append(accuracy)
        if accuracy >= TARGET_ACCURACY:
            rounds_to_target = round_idx + 1
            break
    test_accuracy = float(round_accuracies[-1]) if round_accuracies else 0.0
    accuracy_std = float(np.std(round_accuracies, ddof=0)) if round_accuracies else 0.0
    return {'test_accuracy': test_accuracy, 'accuracy_std': accuracy_std, 'rounds_to_target': rounds_to_target, 'round_accuracies': round_accuracies}
