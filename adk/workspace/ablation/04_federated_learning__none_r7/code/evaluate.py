"""Runs the full experimental protocol sweeping Dirichlet data-heterogeneity levels and federated learning methods (FedAvg and FedProx) over all repetitions and seeds, returning per-round accuracy and loss arrays for every method-condition combination."""
from data import generate_non_iid_data
from methods import fed_avg, fed_prox
from params import DIRICHLET_LEVELS, N_CLIENTS, N_SAMPLES, N_CLASSES, N_FEATURES, N_ROUNDS, N_REPS, SEEDS, LEARNING_RATE, LOCAL_EPOCHS, PROX_MUT, STRAGGLER_RATE
from typing import Any

def run_experiment() -> list[dict[str, Any]]:
    """Executes the full experimental sweep across every combination of Dirichlet concentration level, FL method, and repetition."""
    results: list[dict[str, Any]] = []
    for alpha in DIRICHLET_LEVELS:
        for method in ['fed_avg', 'fed_prox']:
            for rep in range(N_REPS):
                seed = SEEDS[rep]
                client_X, client_y, test_X, test_y = generate_non_iid_data(alpha, N_CLIENTS, N_SAMPLES, N_CLASSES, N_FEATURES, seed)
                if method == 'fed_avg':
                    method_result = fed_avg(client_X, client_y, test_X, test_y, N_ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, STRAGGLER_RATE, seed)
                else:
                    method_result = fed_prox(client_X, client_y, test_X, test_y, N_ROUNDS, LEARNING_RATE, LOCAL_EPOCHS, PROX_MUT, STRAGGLER_RATE, seed)
                accuracies = list(method_result['per_round_accuracies'])
                losses = list(method_result['per_round_losses'])
                results.append({
                    'method': method,
                    'alpha': alpha,
                    'run_index': rep,
                    'seed': seed,
                    'per_round_accuracies': accuracies,
                    'per_round_losses': losses,
                    'final_test_loss': method_result['final_test_loss']
                })
    return results
