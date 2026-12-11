"""Implement the FedAvg baseline algorithm by orchestrating server rounds with standard weighted averaging of client models, without any proximal term."""
import numpy as np
from parameters import N_CLIENTS, N_ROUNDS, N_SEEDS
from server import Server
from client import Client
from straggler import select_participating_clients

_FEDAVG_MU: float = 0.0

def run_fedavg(data_partition: list, test_data: tuple, straggler_fraction: float, seed: int) -> list:
    """Run the full FedAvg federated training loop for N_ROUNDS rounds.

    Args:
        data_partition: List of per-client data splits; each element is (x_i, y_i).
        test_data: Tuple (test_x, test_y) for evaluating the global model each round.
        straggler_fraction: Fraction of clients that drop out each round.
        seed: Integer random seed governing client permutation and straggler selection.

    Returns:
        The server's round_history: a list of N_ROUNDS dicts with keys
        'round', 'accuracy', 'n_participating', 'drift'.
    """
    test_x, test_y = test_data
    rng = np.random.default_rng(seed)
    client_seed_map = rng.permutation(N_CLIENTS)
    clients: list = []
    for i in range(N_CLIENTS):
        x_i, y_i = data_partition[i]
        clients.append(Client(client_id=i, x=x_i, y=y_i))
    server = Server(n_clients=N_CLIENTS, clients=clients)
    server.initialize_global_model()
    round_history: list = []
    for round_idx in range(N_ROUNDS):
        participating = select_participating_clients(N_CLIENTS, straggler_fraction, int(client_seed_map[round_idx % len(client_seed_map)]))
        g_coef = server.global_coef
        g_intercept = server.global_intercept
        client_models: list = []
        for i in range(N_CLIENTS):
            if i in participating:
                if g_coef is not None and g_intercept is not None:
                    coef, intercept = clients[i].train_local(g_coef, g_intercept, _FEDAVG_MU)
                    client_models.append((coef, intercept))
                else:
                    client_models.append(None)
            else:
                client_models.append(None)
        weights = [float(len(data_partition[i][0])) if i in participating else 0.0 for i in range(N_CLIENTS)]
        server.run_round(client_models, weights)
        coef_g, intercept_g = server.get_global_model()
        if coef_g is not None and intercept_g is not None:
            acc = float(np.mean(server.evaluate((coef_g, intercept_g), test_x, test_y)))
            server.round_history[-1]['accuracy'] = acc
        round_history = server.get_round_history()
    return round_history[:N_ROUNDS]
