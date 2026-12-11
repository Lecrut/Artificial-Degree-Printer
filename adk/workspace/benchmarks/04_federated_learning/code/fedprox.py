"""Implement the FedProx algorithm with a configurable proximal parameter mu that penalizes deviation from the global model during local updates, controlling client drift."""
import numpy as np
from parameters import N_CLIENTS, N_ROUNDS
from server import Server
from client import Client
from straggler import select_participating_clients

def run_fedprox(data_partition: list, test_data: tuple, mu: float, straggler_fraction: float, seed: int) -> list:
    """Run the FedProx federated learning algorithm for one complete experiment and return the training history."""
    test_x, test_y = test_data

    # (1) Create a list of Client objects, one per partition
    client_list: list[Client] = []
    for i, (x_i, y_i) in enumerate(data_partition):
        client_list.append(Client(client_id=i, x=x_i, y=y_i))

    # (2) Create Server
    server = Server(n_clients=N_CLIENTS, clients=client_list)

    # (3) Initialize global model to zeros
    server.initialize_global_model()

    # (4) Loop over N_ROUNDS rounds
    for r in range(N_ROUNDS):
        # Compute per-round seed
        round_seed = seed + r

        # Get participating client indices
        participating_indices = select_participating_clients(N_CLIENTS, straggler_fraction, round_seed)

        # Get current global model parameters
        global_coef, global_intercept = server.get_global_model()

        # Build client_models list: tuples for participating, None for others
        client_models: list[tuple | None] = [None] * N_CLIENTS
        for idx in participating_indices:
            coef, intercept = client_list[idx].train_local(global_coef, global_intercept, mu)
            client_models[idx] = (coef, intercept)

        # Assign uniform weights (1.0 / N_CLIENTS) for all clients
        weights = [1.0 / N_CLIENTS] * N_CLIENTS

        # Perform aggregation and update global state
        server.run_round(client_models, weights)

        # Evaluate the new global model on test data and update accuracy
        updated_coef, updated_intercept = server.get_global_model()
        if updated_coef is not None:
            global_weights = (updated_coef, updated_intercept)
            accuracy = server.evaluate(global_weights, test_x, test_y)
        else:
            accuracy = -1.0

        # Update the accuracy field of the last round_history entry
        server.round_history[-1]['accuracy'] = accuracy

    # (5) Return the server's round_history
    return server.round_history
